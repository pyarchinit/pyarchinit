"""Provenance of the media: the site's defaults, and a few media at once.

Nobody fills the provenance medium by medium. The site says once who its
photographer is and under which licence its files go; a medium sent to a
StratiGraph room takes them (``modules.stratigraph.media_provenance``), and
the camera's EXIF gives its author and date when it has them. These windows
are for the site's defaults and for the exceptions: a colleague's photos, an
archive image with its URL or DOI.
"""
from __future__ import annotations

from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout,
                                 QLabel, QLineEdit, QMessageBox, QPushButton,
                                 QVBoxLayout)

from .stratigraph_i18n import lang

TEXTS = {
    "site_title": {
        "it": "Provenienza dei media del sito", "en": "Provenance of the site's media",
        "de": "Herkunft der Medien der Fundstelle", "es": "Procedencia de los medios del sitio",
        "fr": "Provenance des médias du site", "ar": "مصدر وسائط الموقع",
        "ca": "Procedència dels mitjans del jaciment", "ro": "Proveniența fișierelor media ale sitului",
        "pt": "Proveniência dos media do sítio", "el": "Προέλευση των πολυμέσων της θέσης",
        "pl": "Pochodzenie mediów stanowiska"},
    "site_intro": {
        "it": "Valori predefiniti per le foto e i file del sito «{site}». Al primo invio a una stanza "
              "StratiGraph ogni media senza valori propri prende questi; l'autore e la data scritti "
              "dalla fotocamera (EXIF) hanno la precedenza.",
        "en": "Defaults for the photos and files of the site «{site}». At the first send to a StratiGraph "
              "room each medium without values of its own takes these; the author and date written by "
              "the camera (EXIF) come first.",
        "de": "Standardwerte für die Fotos und Dateien der Fundstelle «{site}». Beim ersten Senden an einen "
              "StratiGraph-Raum übernimmt jedes Medium ohne eigene Werte diese; Autor und Datum aus der "
              "Kamera (EXIF) haben Vorrang.",
        "es": "Valores predeterminados para las fotos y archivos del sitio «{site}». En el primer envío a una "
              "sala StratiGraph cada medio sin valores propios toma estos; el autor y la fecha escritos por "
              "la cámara (EXIF) tienen prioridad.",
        "fr": "Valeurs par défaut pour les photos et fichiers du site « {site} ». Au premier envoi vers une "
              "salle StratiGraph, chaque média sans valeurs propres prend celles-ci ; l'auteur et la date "
              "écrits par l'appareil (EXIF) passent avant.",
        "ar": "القيم الافتراضية لصور وملفات الموقع «{site}». عند أول إرسال إلى غرفة StratiGraph يأخذ كل وسيط "
              "بلا قيم خاصة هذه القيم؛ ولِلمؤلف والتاريخ اللذين تكتبهما الكاميرا (EXIF) الأولوية.",
        "ca": "Valors predeterminats per a les fotos i fitxers del jaciment «{site}». En el primer enviament a "
              "una sala StratiGraph cada mitjà sense valors propis pren aquests; l'autor i la data escrits "
              "per la càmera (EXIF) tenen prioritat.",
        "ro": "Valori implicite pentru fotografiile și fișierele sitului «{site}». La prima trimitere într-o "
              "cameră StratiGraph, fiecare fișier fără valori proprii le preia; autorul și data scrise de "
              "aparat (EXIF) au prioritate.",
        "pt": "Valores predefinidos para as fotografias e ficheiros do sítio «{site}». No primeiro envio para "
              "uma sala StratiGraph cada media sem valores próprios recebe estes; o autor e a data escritos "
              "pela câmara (EXIF) têm prioridade.",
        "el": "Προεπιλογές για τις φωτογραφίες και τα αρχεία της θέσης «{site}». Στην πρώτη αποστολή σε "
              "αίθουσα StratiGraph κάθε πολυμέσο χωρίς δικές του τιμές παίρνει αυτές· ο δημιουργός και η "
              "ημερομηνία της φωτογραφικής μηχανής (EXIF) προηγούνται.",
        "pl": "Wartości domyślne dla zdjęć i plików stanowiska «{site}». Przy pierwszym wysłaniu do pokoju StratiGraph każde medium bez własnych wartości otrzymuje te; autor i data zapisane przez aparat (EXIF) mają pierwszeństwo."},
    "photographer": {
        "it": "Fotografo predefinito", "en": "Default photographer", "de": "Standard-Fotograf",
        "es": "Fotógrafo predeterminado", "fr": "Photographe par défaut", "ar": "المصوّر الافتراضي",
        "ca": "Fotògraf predeterminat", "ro": "Fotograf implicit", "pt": "Fotógrafo predefinido",
        "el": "Προεπιλεγμένος φωτογράφος",
        "pl": "Domyślny fotograf"},
    "orcid": {
        "it": "ORCID (se c'è)", "en": "ORCID (if any)", "de": "ORCID (falls vorhanden)",
        "es": "ORCID (si lo hay)", "fr": "ORCID (s'il existe)", "ar": "ORCID (إن وُجد)",
        "ca": "ORCID (si n'hi ha)", "ro": "ORCID (dacă există)", "pt": "ORCID (se existir)",
        "el": "ORCID (αν υπάρχει)",
        "pl": "ORCID (jeśli jest)"},
    "licence": {
        "it": "Licenza", "en": "Licence", "de": "Lizenz", "es": "Licencia", "fr": "Licence",
        "ar": "الترخيص", "ca": "Llicència", "ro": "Licență", "pt": "Licença", "el": "Άδεια",
        "pl": "Licencja"},
    "counts": {
        "it": "{n} media del sito, {w} senza licenza propria.",
        "en": "{n} media of the site, {w} without a licence of their own.",
        "de": "{n} Medien der Fundstelle, {w} ohne eigene Lizenz.",
        "es": "{n} medios del sitio, {w} sin licencia propia.",
        "fr": "{n} médias du site, {w} sans licence propre.",
        "ar": "{n} وسيطًا في الموقع، {w} منها بلا ترخيص خاص.",
        "ca": "{n} mitjans del jaciment, {w} sense llicència pròpia.",
        "ro": "{n} fișiere media ale sitului, {w} fără licență proprie.",
        "pt": "{n} media do sítio, {w} sem licença própria.",
        "el": "{n} πολυμέσα της θέσης, {w} χωρίς δική τους άδεια.",
        "pl": "Media stanowiska: {n}, bez własnej licencji: {w}."},
    "apply": {
        "it": "Applica ora ai media senza valori", "en": "Apply now to the media without values",
        "de": "Jetzt auf Medien ohne Werte anwenden", "es": "Aplicar ahora a los medios sin valores",
        "fr": "Appliquer maintenant aux médias sans valeurs", "ar": "طبّق الآن على الوسائط بلا قيم",
        "ca": "Aplica ara als mitjans sense valors", "ro": "Aplică acum fișierelor fără valori",
        "pt": "Aplicar agora aos media sem valores", "el": "Εφαρμογή τώρα στα πολυμέσα χωρίς τιμές",
        "pl": "Zastosuj teraz do mediów bez wartości"},
    "applied": {
        "it": "Valori del sito scritti in {n} media.", "en": "Site values written into {n} media.",
        "de": "Werte der Fundstelle in {n} Medien geschrieben.", "es": "Valores del sitio escritos en {n} medios.",
        "fr": "Valeurs du site écrites dans {n} médias.", "ar": "كُتبت قيم الموقع في {n} وسيطًا.",
        "ca": "Valors del jaciment escrits en {n} mitjans.", "ro": "Valorile sitului scrise în {n} fișiere.",
        "pt": "Valores do sítio escritos em {n} media.", "el": "Οι τιμές της θέσης γράφτηκαν σε {n} πολυμέσα.",
        "pl": "Wartości stanowiska zapisane w mediach: {n}."},
    "media_title": {
        "it": "Provenienza di {n} media", "en": "Provenance of {n} media", "de": "Herkunft von {n} Medien",
        "es": "Procedencia de {n} medios", "fr": "Provenance de {n} médias", "ar": "مصدر {n} وسيطًا",
        "ca": "Procedència de {n} mitjans", "ro": "Proveniența a {n} fișiere media",
        "pt": "Proveniência de {n} media", "el": "Προέλευση {n} πολυμέσων", "pl": "Pochodzenie mediów: {n}"},
    "media_intro": {
        "it": "Solo i campi compilati vengono scritti; quelli vuoti restano come sono.",
        "en": "Only the fields filled in are written; the empty ones stay as they are.",
        "de": "Nur ausgefüllte Felder werden geschrieben; leere bleiben, wie sie sind.",
        "es": "Solo se escriben los campos rellenados; los vacíos quedan como están.",
        "fr": "Seuls les champs remplis sont écrits ; les champs vides restent tels quels.",
        "ar": "تُكتب الحقول المعبأة فقط؛ وتبقى الفارغة كما هي.",
        "ca": "Només s'escriuen els camps omplerts; els buits queden com estan.",
        "ro": "Se scriu doar câmpurile completate; cele goale rămân neschimbate.",
        "pt": "Só os campos preenchidos são escritos; os vazios ficam como estão.",
        "el": "Γράφονται μόνο τα συμπληρωμένα πεδία· τα κενά μένουν ως έχουν.",
        "pl": "Zapisywane są tylko wypełnione pola; puste pozostają bez zmian."},
    "author": {
        "it": "Autore", "en": "Author", "de": "Autor", "es": "Autor", "fr": "Auteur", "ar": "المؤلف",
        "ca": "Autor", "ro": "Autor", "pt": "Autor", "el": "Δημιουργός", "pl": "Autor"},
    "date": {
        "it": "Data di acquisizione (AAAA-MM-GG)", "en": "Date taken (YYYY-MM-DD)",
        "de": "Aufnahmedatum (JJJJ-MM-TT)", "es": "Fecha de captura (AAAA-MM-DD)",
        "fr": "Date de prise de vue (AAAA-MM-JJ)", "ar": "تاريخ الالتقاط (YYYY-MM-DD)",
        "ca": "Data de captura (AAAA-MM-DD)", "ro": "Data capturii (AAAA-LL-ZZ)",
        "pt": "Data de captura (AAAA-MM-DD)", "el": "Ημερομηνία λήψης (ΕΕΕΕ-ΜΜ-ΗΗ)",
        "pl": "Data wykonania (RRRR-MM-DD)"},
    "source": {
        "it": "Fonte (URL o DOI, per immagini d'archivio o scaricate)",
        "en": "Source (URL or DOI, for archive or downloaded images)",
        "de": "Quelle (URL oder DOI, für Archiv- oder heruntergeladene Bilder)",
        "es": "Fuente (URL o DOI, para imágenes de archivo o descargadas)",
        "fr": "Source (URL ou DOI, pour images d'archives ou téléchargées)",
        "ar": "المصدر (URL أو DOI، للصور الأرشيفية أو المنزّلة)",
        "ca": "Font (URL o DOI, per a imatges d'arxiu o baixades)",
        "ro": "Sursă (URL sau DOI, pentru imagini de arhivă sau descărcate)",
        "pt": "Fonte (URL ou DOI, para imagens de arquivo ou descarregadas)",
        "el": "Πηγή (URL ή DOI, για εικόνες αρχείου ή που κατέβηκαν)",
        "pl": "Źródło (URL lub DOI, dla obrazów archiwalnych lub pobranych)"},
    "written": {
        "it": "Provenienza scritta in {n} media.", "en": "Provenance written into {n} media.",
        "de": "Herkunft in {n} Medien geschrieben.", "es": "Procedencia escrita en {n} medios.",
        "fr": "Provenance écrite dans {n} médias.", "ar": "كُتب المصدر في {n} وسيطًا.",
        "ca": "Procedència escrita en {n} mitjans.", "ro": "Proveniența scrisă în {n} fișiere media.",
        "pt": "Proveniência escrita em {n} media.", "el": "Η προέλευση γράφτηκε σε {n} πολυμέσα.",
        "pl": "Pochodzenie zapisane w mediach: {n}."},
    "no_selection": {
        "it": "Seleziona prima uno o più media.", "en": "Select one or more media first.",
        "de": "Zuerst ein oder mehrere Medien auswählen.", "es": "Selecciona primero uno o más medios.",
        "fr": "Sélectionnez d'abord un ou plusieurs médias.", "ar": "اختر وسيطًا واحدًا أو أكثر أولًا.",
        "ca": "Selecciona primer un o més mitjans.", "ro": "Selectează mai întâi unul sau mai multe fișiere.",
        "pt": "Seleciona primeiro um ou mais media.", "el": "Επιλέξτε πρώτα ένα ή περισσότερα πολυμέσα.",
        "pl": "Najpierw wybierz jedno lub więcej mediów."},
    "same_names": {
        "it": "Attenzione: {names} nomi selezionati corrispondono a {n} media nel database (file diversi con lo stesso nome). Verranno modificati tutti.",
        "en": "Note: {names} selected names match {n} media in the database (different files with the same name). All of them will be changed.",
        "de": "Achtung: {names} ausgewählte Namen entsprechen {n} Medien in der Datenbank (verschiedene Dateien mit gleichem Namen). Alle werden geändert.",
        "es": "Atención: {names} nombres seleccionados corresponden a {n} medios en la base de datos (archivos distintos con el mismo nombre). Se modificarán todos.",
        "fr": "Attention : {names} noms sélectionnés correspondent à {n} médias dans la base (fichiers différents de même nom). Tous seront modifiés.",
        "ar": "تنبيه: {names} اسمًا محددًا يطابق {n} وسيطًا في قاعدة البيانات (ملفات مختلفة بالاسم نفسه). ستُعدَّل كلها.",
        "ca": "Atenció: {names} noms seleccionats corresponen a {n} mitjans a la base de dades (fitxers diferents amb el mateix nom). Es modificaran tots.",
        "ro": "Atenție: {names} nume selectate corespund la {n} fișiere media în baza de date (fișiere diferite cu același nume). Vor fi modificate toate.",
        "pt": "Atenção: {names} nomes selecionados correspondem a {n} media na base de dados (ficheiros diferentes com o mesmo nome). Serão todos alterados.",
        "el": "Προσοχή: {names} επιλεγμένα ονόματα αντιστοιχούν σε {n} πολυμέσα στη βάση (διαφορετικά αρχεία με το ίδιο όνομα). Θα αλλάξουν όλα.",
        "pl": "Uwaga: wybrane nazwy ({names}) odpowiadają {n} mediom w bazie danych (różne pliki o tej samej nazwie). Wszystkie zostaną zmienione."},
    "action": {
        "it": "Provenienza dei media…", "en": "Media provenance…", "de": "Herkunft der Medien…",
        "es": "Procedencia de los medios…", "fr": "Provenance des médias…", "ar": "مصدر الوسائط…",
        "ca": "Procedència dels mitjans…", "ro": "Proveniența fișierelor media…",
        "pt": "Proveniência dos media…", "el": "Προέλευση πολυμέσων…", "pl": "Pochodzenie mediów…"},
}


def _mp():
    """The provenance module, from the plugin package or (tests) the plugin root."""
    try:
        from ..modules.stratigraph import media_provenance
    except (ImportError, ValueError):
        from modules.stratigraph import media_provenance
    return media_provenance


def t(key: str, **values) -> str:
    entry = TEXTS.get(key) or {}
    text = entry.get(lang()) or entry.get("en") or key
    return text.format(**values) if values else text


def _licence_box(current: str = "") -> QComboBox:
    LICENCES = _mp().LICENCES
    box = QComboBox()
    box.setEditable(True)
    box.addItem("")
    box.addItems(list(LICENCES))
    box.setCurrentText(current or "")
    return box


class SiteProvenanceDialog(QDialog):
    """The site's photographer and licence, once for the whole excavation."""

    def __init__(self, connection_url: str, site: str, parent=None):
        super().__init__(parent)
        from sqlalchemy import create_engine
        MP = _mp()
        self.MP, self.connection_url, self.site = MP, connection_url, site
        self.setWindowTitle(t("site_title"))
        with create_engine(connection_url).connect() as conn:
            current = MP.site_defaults(conn, site)
        intro = QLabel(t("site_intro", site=site))
        intro.setWordWrap(True)
        self.photographer = QLineEdit(current.get("fotografo", ""))
        self.orcid = QLineEdit(current.get("fotografo_orcid", ""))
        self.orcid.setPlaceholderText("0000-0002-1825-0097")
        self.licence = _licence_box(current.get("licenza", ""))
        self.counts = QLabel()
        self.btn_apply = QPushButton(t("apply"))
        form = QFormLayout()
        form.addRow(t("photographer"), self.photographer)
        form.addRow(t("orcid"), self.orcid)
        form.addRow(t("licence"), self.licence)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save
                                   | QDialogButtonBox.StandardButton.Cancel)
        root = QVBoxLayout(self)
        root.addWidget(intro)
        root.addLayout(form)
        root.addWidget(self.counts)
        root.addWidget(self.btn_apply)
        root.addWidget(buttons)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        self.btn_apply.clicked.connect(self._apply)
        self._count()
        self.resize(520, 300)

    def _count(self):
        found = self.MP.without_licence(self.connection_url, self.site)
        self.counts.setText(t("counts", n=found["media"], w=found["without"]))

    def _values(self):
        return {"fotografo": self.photographer.text(),
                "fotografo_orcid": self.MP.orcid(self.orcid.text()) or self.orcid.text(),
                "licenza": self.licence.currentText()}

    def _apply(self):
        self.MP.save_site_defaults(self.connection_url, self.site, self._values())
        n = self.MP.apply_site_defaults(self.connection_url, self.site)
        QMessageBox.information(self, t("site_title"), t("applied", n=n))
        self._count()

    def _save(self):
        self.MP.save_site_defaults(self.connection_url, self.site, self._values())
        self.accept()


class MediaProvenanceDialog(QDialog):
    """The same provenance on several media at once: the exceptions."""

    def __init__(self, connection_url: str, ids, parent=None, names: int = 0):
        super().__init__(parent)
        MP = _mp()
        self.MP, self.connection_url, self.ids = MP, connection_url, [int(i) for i in ids]
        self.setWindowTitle(t("media_title", n=len(self.ids)))
        text = t("media_intro")
        if names and len(self.ids) > names:
            # the media manager knows its media by name: say when a name is many files
            text += "\n\n" + t("same_names", names=names, n=len(self.ids))
        intro = QLabel(text)
        intro.setWordWrap(True)
        self.author = QLineEdit()
        self.orcid = QLineEdit()
        self.orcid.setPlaceholderText("0000-0002-1825-0097")
        self.licence = _licence_box()
        self.date = QLineEdit()
        self.date.setPlaceholderText("2026-06-14")
        self.source = QLineEdit()
        self.source.setPlaceholderText("https://… / 10.xxxx/…")
        form = QFormLayout()
        form.addRow(t("author"), self.author)
        form.addRow(t("orcid"), self.orcid)
        form.addRow(t("licence"), self.licence)
        form.addRow(t("date"), self.date)
        form.addRow(t("source"), self.source)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save
                                   | QDialogButtonBox.StandardButton.Cancel)
        root = QVBoxLayout(self)
        root.addWidget(intro)
        root.addLayout(form)
        root.addWidget(buttons)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        self.resize(520, 280)

    def _save(self):
        values = {"autore": self.author.text(), "autore_orcid": self.orcid.text(),
                  "licenza": self.licence.currentText(), "data_acquisizione": self.date.text(),
                  "fonte_url": self.source.text()}
        # an empty field leaves the column alone
        values = {k: v for k, v in values.items() if str(v).strip()}
        n = self.MP.set_media_values(self.connection_url, self.ids, values) if values else 0
        QMessageBox.information(self, self.windowTitle(), t("written", n=n))
        self.accept()


def media_ids_for_names(connection_url: str, names) -> list:
    """``id_media`` of the media the media manager shows by name."""
    from sqlalchemy import create_engine, text
    ids = []
    with create_engine(connection_url).connect() as conn:
        for name in names:
            ids += [r[0] for r in conn.execute(text(
                "SELECT id_media FROM media_thumb_table WHERE media_filename = :n"), {"n": str(name)})]
    return sorted(set(ids))
