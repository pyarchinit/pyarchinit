import datetime
from datetime import date
from .pdf_page_label import page_label
from reportlab.lib import colors
from reportlab.lib.pagesizes import (A4)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image
from reportlab.platypus.paragraph import Paragraph
from .pyarchinit_OS_utility import *
from ..db.pyarchinit_conn_strings import Connection
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT_BOLD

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
        self.setFont("Helvetica", 8)
        self.drawRightString(200*mm, 20*mm, page_label(self._pageNumber, page_count)) #scheda us verticale 200mm x 20 mm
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
        self.setFont("Helvetica", 8)
        self.drawRightString(270*mm, 10*mm, page_label(self._pageNumber, page_count)) #scheda us verticale 200mm x 20 mm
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
        divelog_id = Paragraph("<b>Dive ID</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>Artefact ID</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Site</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Area</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Form</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Specific Part</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Category</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Typology</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Depth</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Retrieved</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Percent of inclusion</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Provenance</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Clay</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Surfaces</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Surface Treatment</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Conservation</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Period</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>State</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Samples</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Diameter Max</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diameter Rim</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diameter Bottom</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Total Height</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Preserved Height</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Base Height</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Thickness Min</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Thickness Max</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Description</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Date</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Year</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Photographed</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Drawing</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Wheel Made</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>ID Immersione</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Reperto</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Sito</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Area</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Inclusi</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Parte Specifica</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Categoria</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Tipologia</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Profondità</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Recuperato</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Percentuale inclusi</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Provenienza</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Argilla</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Superfici</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Trattamento Superficie</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Conservazione</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Periodo</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>Stato</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Campioni</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Diametro Max</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diametro Orlo</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diametro Fondo</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Altezza Totale</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Altezza Conservata</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Altezza Base</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Spessore Min</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Spessore Max</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Descrizione</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Anno</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografato</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Disegno</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Tornito</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>Tauch-ID</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>Artefakt-ID</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Fundort</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Bereich</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Einschlüsse</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Form</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Spezifisches Teil</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Kategorie</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Typologie</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Tiefe</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Geborgen</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Prozent Einschlüsse</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Herkunft</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Ton</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Oberfläche</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Oberflächenbehandlung</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Erhaltung</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Periode</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>Zustand</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Proben</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Max Durchmesser</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Randdurchmesser</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Bodendurchmesser</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Gesamthöhe</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Erhaltene Höhe</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Basishöhe</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Min Dicke</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Max Dicke</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Beschreibung</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Datum</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Jahr</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiert</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Zeichnung</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Scheibengedreht</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>ID Plongée</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefact</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Site</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Zone</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Forme</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Partie Spécifique</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Catégorie</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Typologie</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Profondeur</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Récupéré</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Pourcentage inclusions</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Provenance</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Argile</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Surfaces</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Traitement Surface</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Conservation</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Période</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>État</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Échantillons</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Diamètre Max</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diamètre Bord</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diamètre Fond</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Hauteur Totale</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Hauteur Conservée</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Hauteur Base</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Épaisseur Min</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Épaisseur Max</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Description</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Date</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Année</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Photographié</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Dessin</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Tourné</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>ID Inmersión</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefacto</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Sitio</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Área</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Inclusiones</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Parte Específica</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Categoría</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Tipología</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Profundidad</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Recuperado</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Porcentaje inclusiones</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Procedencia</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Arcilla</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Superficies</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Tratamiento Superficie</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Conservación</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Período</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>Estado</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Muestras</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Diámetro Máx</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diámetro Borde</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diámetro Fondo</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Altura Total</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Altura Conservada</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Altura Base</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Espesor Mín</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Espesor Máx</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Descripción</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Fecha</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Año</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiado</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Dibujo</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Torneado</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>رقم الغوص</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>رقم القطعة</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>الموقع</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>المنطقة</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>الشوائب</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>الشكل</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>الجزء المحدد</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>الفئة</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>التصنيف</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>العمق</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>مسترجع</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>نسبة الشوائب</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>المصدر</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>مونسل الطين</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>مونسل السطح</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>معالجة السطح</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>الحفظ</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>الفترة</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>الحالة</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>العينات</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>القطر الأقصى</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>قطر الحافة</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>قطر القاع</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>الارتفاع الكلي</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>الارتفاع المحفوظ</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>ارتفاع القاعدة</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>السماكة الدنيا</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>السماكة القصوى</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>الوصف</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>التاريخ</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>السنة</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>مصور</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>رسم</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>مصنوع بالدولاب</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>ID Immersió</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefacte</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Jaciment</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Àrea</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Part Específica</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Categoria</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Tipologia</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Profunditat</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Recuperat</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Percentatge inclusions</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Procedència</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell Argila</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell Superfícies</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Tractament Superfície</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Conservació</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Període</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>Estat</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Mostres</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Diàmetre Màx</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diàmetre Vora</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diàmetre Fons</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Alçada Total</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Alçada Conservada</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Alçada Base</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Gruix Mín</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Gruix Màx</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Descripció</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Any</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiat</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Dibuix</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Tornejat</b><br/>"  + self.wheel_made, styNormal)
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
        divelog_id = Paragraph("<b>ID nurkowania</b><br/>"  + str(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID zabytku</b><br/>"  + self.artefact_id, styNormal)
        sito = Paragraph("<b>Stanowisko</b><br/>"  + self.sito, styNormal)
        area = Paragraph("<b>Obszar</b><br/>"  + self.area, styNormal)
        fabric = Paragraph("<b>Masa ceramiczna</b><br/>"  + self.fabric, styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + self.specific_shape, styNormal)
        specific_part = Paragraph("<b>Część naczynia</b><br/>"  + self.specific_part, styNormal)
        category = Paragraph("<b>Kategoria</b><br/>"  + self.category, styNormal)
        typology = Paragraph("<b>Typologia</b><br/>"  + self.typology, styNormal)
        depth = Paragraph("<b>Głębokość</b><br/>"  + self.depth, styNormal)
        retrieved = Paragraph("<b>Wydobyty</b><br/>"  + self.retrieved, styNormal)
        percent = Paragraph("<b>Udział domieszek (%)</b><br/>"  + self.percent , styNormal)
        provenience=Paragraph("<b>Pochodzenie</b><br/>"  + self.provenience, styNormal)
        munsell = Paragraph("<b>Munsell gliny</b><br/>"  + self.munsell, styNormal)
        munsell_surf = Paragraph("<b>Munsell powierzchni</b><br/>"  + self.munsell_surf, styNormal)
        surf_trat = Paragraph("<b>Obróbka powierzchni</b><br/>"  + self.surf_trat, styNormal)
        treatment = Paragraph("<b>Konserwacja</b><br/>"  + self.treatment, styNormal)
        period = Paragraph("<b>Okres</b><br/>"  + self.period, styNormal)
        state = Paragraph("<b>Stan</b><br/>"  + self.state, styNormal)
        samples = Paragraph("<b>Próbki</b><br/>"  + self.samples, styNormal)
        diametro_max = Paragraph("<b>Średnica maks.</b><br/>"  + str(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Średnica wylewu</b><br/>"  + str(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Średnica dna</b><br/>"  + str(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Wysokość całkowita</b><br/>"  + str(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Wysokość zachowana</b><br/>"  + str(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Wysokość podstawy</b><br/>"  + str(self.base_height), styNormal)
        thickmin = Paragraph("<b>Grubość min.</b><br/>"  + str(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Grubość maks.</b><br/>"  + str(self.thickmax), styNormal)
        description = Paragraph("<b>Opis</b><br/>"  + self.description, styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + self.data_, styNormal)
        anno = Paragraph("<b>Rok</b><br/>"  + str(self.anno), styNormal)
        photographed = Paragraph("<b>Sfotografowany</b><br/>"  + self.photographed, styNormal)
        drawing = Paragraph("<b>Rysunek</b><br/>"  + self.drawing, styNormal)
        wheel_made = Paragraph("<b>Toczony na kole</b><br/>"  + self.wheel_made, styNormal)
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


class FOTO_index_pdf_sheet_2(object):
    """PDF sheet for pottery list WITH thumbnail"""

    def __init__(self, data):
        self.sito = data[0]
        self.id_number = data[5]
        self.area = data[1]
        self.us = data[2]
        self.sector = data[3]
        self.anno = data[4]
        self.description = data[6]
        self.foto = data[7]
        self.thumbnail = data[8]
        self.photo = data[9] if len(data) > 9 else ''
        self.drawing = data[10] if len(data) > 10 else ''

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo and drawing
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        conn = Connection()

        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        id_number = Paragraph("<b>Pottery ID</b><br/>" + str(self.id_number), styNormal)
        area = Paragraph("<b>Area</b><br/>" + str(self.area), styNormal)
        us = Paragraph("<b>SU</b><br/>" + str(self.us), styNormal)
        sector = Paragraph("<b>Sector</b><br/>" + str(self.sector), styNormal)
        foto = Paragraph("<b>Photo ID</b><br/>" + str(self.foto), styNormal)
        decription = Paragraph("<b>Note</b><br/>" + str(self.description), styNormal)
        anno = Paragraph("<b>Year</b><br/>" + str(self.anno), styNormal)

        # Photo and Drawing with wordwrap
        photo_text = str(self.photo).replace('; ', '<br/>') if self.photo else ''
        drawing_text = str(self.drawing).replace('; ', '<br/>') if self.drawing else ''
        photo = Paragraph("<b>Photo</b><br/>" + photo_text, styWrap)
        drawing = Paragraph("<b>Drawing</b><br/>" + drawing_text, styWrap)

        try:
            logo = Image(self.thumbnail)
            logo.drawHeight = 0.8 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 0.8 * inch
            logo.hAlign = "CENTER"
            thumbnail = logo
        except Exception:  # thumbnail missing on disk: one row, not the whole list
            thumbnail = Paragraph("<b>IMG</b><br/>n/a", styNormal)
        data = [
            id_number,
            area,
            us,
            sector,
            anno,
            decription,
            foto,
            photo,
            drawing,
            thumbnail
        ]

        return data
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles
class FOTO_index_pdf_sheet(object):
    """PDF sheet for pottery list WITHOUT thumbnail"""

    def __init__(self, data):
        self.sito = data[0]
        self.id_number = data[5]
        self.area = data[1]
        self.us = data[2]
        self.sector = data[3]
        self.anno = data[4]
        self.description = data[6]
        self.foto = data[7]
        self.photo = data[9] if len(data) > 9 else ''
        self.drawing = data[10] if len(data) > 10 else ''

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo and drawing
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        conn = Connection()

        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        id_number = Paragraph("<b>Pottery ID</b><br/>" + str(self.id_number), styNormal)
        area = Paragraph("<b>Area</b><br/>" + str(self.area), styNormal)
        us = Paragraph("<b>SU</b><br/>" + str(self.us), styNormal)
        sector = Paragraph("<b>Sector</b><br/>" + str(self.sector), styNormal)
        foto = Paragraph("<b>Photo ID</b><br/>" + str(self.foto), styNormal)
        description = Paragraph("<b>Note</b><br/>" + str(self.description), styNormal)
        anno = Paragraph("<b>Year</b><br/>" + str(self.anno), styNormal)

        # Photo and Drawing with wordwrap
        photo_text = str(self.photo).replace('; ', '<br/>') if self.photo else ''
        drawing_text = str(self.drawing).replace('; ', '<br/>') if self.drawing else ''
        photo = Paragraph("<b>Photo</b><br/>" + photo_text, styWrap)
        drawing = Paragraph("<b>Drawing</b><br/>" + drawing_text, styWrap)

        data = [
                id_number,
                area,
                us,
                sector,
                anno,
                description,
                foto,
                photo,
                drawing
                ]

        return data
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles    
class POTTERY_index_pdf:
    def __init__(self, data):
        self.divelog_id =                               data[0]
        self.artefact_id =                          data[1]
        self.anno =                 data[2]
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0 #LEFT
        styNormal.fontSize = 8
        #self.unzip_rapporti_stratigrafici()
        divelog_id = Paragraph("<b>Pottery ID</b><br/>" + str(self.id_number),styNormal)
        artefact_id = Paragraph("<b>Note</b><br/>" + str(self.note),styNormal)
        anno = Paragraph("<b>Year</b><br/>" + str(self.anno),styNormal)
        data1 = [divelog_id,
                artefact_id,
                anno]
        return data1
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
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Pottery.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
        f.close()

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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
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
        doc.build(elements, canvasmaker=NumberedCanvas_USsheet)
        f.close()

    def build_index_POTTERY(self, records, divelog_id):
        HOME = os.environ['PYARCHINIT_HOME']
        PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")
        home_DB_path = '{}{}{}'.format(HOME, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)
        ##      if test_image.drawWidth < 800:
        logo.drawHeight = 1.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5*inch
        # logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        # logo2 = Image(logo_path2)
        # ##      if test_image.drawWidth < 800:
        # logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        # logo2.drawWidth = 0.5*inch
        # #1 row
        logo.hAlign = "LEFT"
        # logo2.hAlign = "CENTER"
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()
        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>Pottery</b><br/><b>Date: %s</b>" % (data), styH1))
        table_data1 = []
        for i in range(len(records)):
            exp_index = POTTERY_index_pdf(records[i])
            table_data1.append(exp_index.getTable())
        styles = exp_index.makeStyles()
        colWidths=[42,60,45,45,45,58,45,58,55,64,64,52,52,65]
        table_data1_formatted = Table(table_data1, colWidths, style=styles)
        table_data1_formatted.hAlign = "LEFT"
        lst.append(table_data1_formatted)
        lst.append(Spacer(0,2))
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Pottery_list.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(29*cm, 21*cm), showBoundary=0)
        doc.build(lst, canvasmaker=NumberedCanvas_USindex)
        f.close()
    def build_index_Foto_2(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(
            Paragraph("<b>List Photo Pottery</b><br/><b> Site: %s,  Date: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        # 10 columns: id_number, area, us, sector, anno, description, foto, photo, drawing, thumbnail
        colWidths = [30, 30, 30, 30, 30, 70, 30, 65, 65, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'List photo thumbnail pottery', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=NumberedCanvas_USsheet)

        f.close()
    def build_index_Foto(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(
            Paragraph("<b>List photo pottery</b><br/><b> Site: %s,  Date: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        # 9 columns: id_number, area, us, sector, anno, description, foto, photo, drawing
        colWidths = [35, 35, 35, 35, 35, 100, 35, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'List photo pottery', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=NumberedCanvas_USsheet)

        f.close()