# PyArchInit - Gestio d'Obra (Site Management)

## Index
1. [Introducció](#introducció)
2. [Accés al mòdul](#accés-al-mòdul)
3. [Tauler d'Obra](#tauler-dobra)
4. [Personal](#personal)
5. [Assistència](#assistència)
6. [Equipament](#equipament)
7. [Pressupost](#pressupost)
8. [Amidament i càlcul DEM](#amidament-i-càlcul-dem)
9. [Visualització 2D i 3D de l'amidament](#visualització-2d-i-3d-de-lamidament)
10. [Exportació PDF i CSV del tauler](#exportació-pdf-i-csv-del-tauler)
11. [Flux de treball recomanat](#flux-de-treball-recomanat)
12. [Resolució de problemes](#resolució-de-problemes)
13. [Preguntes freqüents](#preguntes-freqüents)

---

## Introducció

El mòdul **Gestió d'Obra** reuneix les eines per a la part operativa i administrativa d'una excavació: personal, assistència diària, equipament, pressupost i amidament dels volums excavats a partir de dos DEM. Les dades es guarden a la base de dades de PyArchInit (PostgreSQL o SQLite) juntament amb les de l'excavació, i cada registre pertany a un **lloc**.

<!-- VIDEO: Introducció al mòdul Gestió d'Obra -->
> **Vídeo tutorial**: [Inserir l'enllaç del vídeo d'introducció a la Gestió d'Obra]

### Components del mòdul

El mòdul consta de cinc finestres:

| Finestra | Descripció | Taula |
|----------|------------|-------|
| **Tauler d'Obra** | Resum de pressupost, personal i equipament, amidament, exportació PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (lectura i historial) |
| **Personal** | Dades personals i contractuals de les persones de l'obra | `personale_table` |
| **Assistència** | Registre diari d'assistència, vacances, malalties i hores treballades | `presenze_table` |
| **Equipament** | Inventari de l'equipament amb estat, assignació i manteniments | `attrezzature_table` |
| **Pressupost** | Partides de despesa per any amb imports previstos i efectius, més una pestanya d'anàlisi | `budget_table` |

### Vocabularis (thesaurus)

Els desplegables principals de les fitxes s'omplen des del **Thesaurus** amb els codis **14.1–14.7**. Una base de dades nova no té entrades: les d'exemple, en 11 idiomes, són només a la base de dades d'exemple `pyarchinit_db.sqlite`, i cada projecte les fa servir, les canvia o escriu les seves. La fitxa mostra les de l'idioma de QGIS i després les que només existeixen en un altre. Els desplegables són editables: també s'hi pot escriure un valor a mà.

| Codi | Camp | Valors predeterminats (català) |
|------|------|--------------------------------|
| **14.1** | Personal › Rol | Director, Responsable d'àrea, Arqueòleg, Tècnic, Obrer, Restaurador, Topògraf, Dibuixant, Fotògraf, Estudiant |
| **14.2** | Personal › Tipus de Contracte | Indefinit, Temporal, Col·laboració, Autònom, Voluntari, Pràctiques |
| **14.3** | Assistència › Tipus de Jornada | Laborable, Vacances, Malaltia, Permís, Descans, Desplaçament |
| **14.4** | Equipament › Categoria | Maquinària, Instrument topogràfic, Equip fotogràfic, Eina manual, Equip de seguretat, Equip de laboratori, Vehicle |
| **14.5** | Equipament › Estat | En ús, En manteniment, Fora de servei, Disponible |
| **14.6** | Equipament › Propietat | Propi, Lloguer, Comodat, Préstec |
| **14.7** | Pressupost › Categoria | Personal, Materials, Equipament, Logística, Documentació, Laboratori, Altre |

---

## Accés al mòdul

### Des de la barra d'eines

El mòdul té una barra d'eines pròpia, **«pyArchInit - Gestione Cantiere»**, amb cinc icones (separades en tres grups). Les icones porten el nom en català:

1. **«Tauler d'Obra»** -- obre el tauler de resum
2. **«Personal»** -- obre la fitxa del personal
3. **«Assistència»** -- obre la fitxa d'assistència
4. **«Equipament»** -- obre la fitxa de l'equipament
5. **«Pressupost»** -- obre la fitxa del pressupost

<!-- IMAGE: Barra d'eines Gestió d'Obra amb les 5 icones -->
> **Fig. 1**: Les cinc icones de la barra «pyArchInit - Gestione Cantiere»

### Des del menú

Les mateixes cinc entrades es troben al menú de complements de QGIS (**Plugins**) › **pyArchInit - Archaeological GIS Tools**.

### Permisos

Amb una base de dades **SQLite** l'accés és sempre lliure. Amb **PostgreSQL**, si existeix la taula d'usuaris de pyArchInit (`pyarchinit_users`), les cinc finestres només s'obren per als usuaris actius amb rol **admin** o **responsabile** i per al superusuari `postgres`; als altres els apareix el missatge **«Acces Denegat»**. Un usuari que no figura a la taula, o una base de dades sense la taula, té accés lliure.

---

## Tauler d'Obra

El **Tauler d'Obra** (controlador: `Cantiere.py`) és el quadre de comandament del mòdul. No s'omple: llegeix les dades de les altres fitxes.

### Capçalera: Lloc, Any, Actualitzar

A dalt, sempre visibles, hi ha:

| Control | Funcionament |
|---------|--------------|
| **Lloc** | Llista dels llocs de la fitxa Lloc. Si a la configuració hi ha definit un lloc de treball, se selecciona en obrir |
| **Any** | L'any en curs i els nou anteriors. Val **només per al pressupost**: personal, equipament i historial d'amidaments no depenen de l'any |
| **Actualitzar** | Torna a llegir les dades de la base de dades |

En canviar de lloc o d'any el tauler s'actualitza tot sol.

### Les tres pestanyes

| Pestanya | Contingut |
|----------|-----------|
| **Resum** | A dalt el **Resum Pressupost**; a sota, un al costat de l'altre, els resums **Personal** i **Equipament** |
| **Amidament** | Selecció dels DEM i dels polígons, **Calcular**, àrea i volum, **Desar**, el requadre **Anàlisi de costos**, els botons **Veure 2D**, **Veure 3D**, **Exportar 2DM + 3D** i la taula de l'historial d'amidaments |
| **Exportació** | Els botons **Exportar PDF** i **Exportar CSV** |

<!-- IMAGE: Pestanyes Resum / Amidament / Exportació del Tauler d'Obra -->
> **Fig. 2**: El Tauler d'Obra amb la capçalera Lloc / Any / Actualitzar i les tres pestanyes

### Resum Pressupost

Té en compte les partides de pressupost del lloc i de l'any seleccionats:

- **Previst**: suma dels imports previstos
- **Gastat**: suma dels imports efectius
- **Barra de progrés**: percentatge del gastat sobre el previst (s'atura al 100%; a zero si no hi ha previst)
- **Gràfic de sectors «Pressupost per Categoria»**: imports **efectius** agrupats per categoria (Plotly si està disponible, si no matplotlib). Les partides sense categoria van a «Other». Si cap partida no té import efectiu, el gràfic no es dibuixa

<!-- IMAGE: Resum del pressupost amb barra de progrés i gràfic de sectors -->
> **Fig. 3**: Resum del pressupost amb barra de progrés i gràfic per categoria

### Resum Personal

Llegeix la fitxa Assistència del lloc:

| Indicador | Com es calcula |
|-----------|----------------|
| **Presents** | Files amb un tipus de jornada treballada: «Laborable» o «Desplaçament» (i els seus equivalents en els altres idiomes, a més dels valors de versions anteriors com «Ordinaria», «Mezza giornata», «Formazione») |
| **Vacances** | Files amb tipus de jornada «Vacances» |
| **Malaltia** | Files amb tipus de jornada «Malaltia» |
| **Hores Totals** | Suma d'hores ordinàries i extres del mes en curs |
| **Cost Total** | Suma dels costos diaris del mes en curs |

La comparació no distingeix majúscules i minúscules. «Permís» i «Descans» no entren en cap comptador. Atenció a dos casos alternatius:

- **Presents / Vacances / Malaltia** compten les assistències **d'avui**; si avui no hi ha cap registre, compten **tots** els registres del lloc.
- **Hores Totals / Cost Total** sumen el **mes en curs**; si al mes no hi ha res, sumen **tots** els registres del lloc.

<!-- IMAGE: Resum del personal del tauler -->
> **Fig. 4**: Resum del personal al Tauler d'Obra

### Resum Equipament

| Indicador | Com es calcula |
|-----------|----------------|
| **Total** | Tot l'equipament del lloc |
| **En Ús** | Estat «En ús» (i els equivalents en els altres idiomes) |
| **En Manteniment** | Estat «En manteniment» |
| **Avís de manteniment** | En vermell **«⚠ N manteniments vençuts!»** si hi ha equipament amb **Proper Manteniment** anterior a avui; si no, en verd **«Cap venciment»** |

L'equipament **retirat** («Fora de servei», i els valors antics «Dismessa», «Fuori uso») no genera l'avís. Els estats «Fora de servei» i «Disponible» no tenen comptador propi: només entren a **Total**.

<!-- IMAGE: Resum de l'equipament amb avís de manteniment vençut -->
> **Fig. 5**: Resum de l'equipament amb l'avís dels manteniments vençuts

### Historial d'amidaments

Al final de la pestanya **Amidament** una taula llista els amidaments **desats** per al lloc, amb les columnes **Data**, **Tipus**, **Àrea (m²)**, **Volum (m³)** i **Notes**. El càlcul i el desament es descriuen a la secció [Amidament i càlcul DEM](#amidament-i-càlcul-dem).

---

## Personal

La fitxa **Personal** (controlador: `Personale.py`) és el registre de les persones de l'obra. Té la barra d'eines DBMS estàndard de PyArchInit (navegació, registre nou, desar, eliminar, cercar, ordenar, mostrar-ho tot).

### Camps de la fitxa

| Secció | Camp | Descripció |
|--------|------|------------|
| Capçalera | **Lloc** | Lloc de l'obra. **Obligatori** |
| Dades Personals | **Nom**, **Cognom** | **Obligatoris** |
| Dades Personals | **Rol** | Desplegable del thesaurus 14.1 |
| Dades Personals | **Qualificació** | Títol professional, text lliure |
| Dades Personals | **NIF** | Amb el lloc forma la clau única: no hi pot haver dues persones amb el mateix NIF al mateix lloc |
| Dades Personals | **Correu**, **Telèfon**, **Adreça** | Contactes |
| Dades Personals | **Data de Naixement** | Calendari |
| Contracte | **Tipus de Contracte** | Desplegable del thesaurus 14.2 |
| Contracte | **Data d'Inici**, **Data Final** | Període del contracte |
| Contracte | **Tarifa Horària** | Euros per hora; la fitxa Assistència la fa servir per calcular el cost de la jornada |
| Contracte | **Tarifa Diària** | Euros per dia; la fitxa Assistència la fa servir (÷ 8 hores) si no hi ha tarifa horària; apareix a la llista del personal de les exportacions del Tauler |
| Contracte | **IBAN** | Dada administrativa |
| Estat | **Actiu** | Casella: marcada = en servei. És només una informació, no filtra les altres fitxes |
| A baix | **Notes** | Text lliure |

Les dates que no s'estableixen es queden a **01/01/2000** i es desen així. Els imports s'escriuen amb el punt decimal; un valor no numèric es descarta.

<!-- IMAGE: Fitxa Personal amb els camps emplenats -->
> **Fig. 6**: La fitxa Personal

---

## Assistència

La fitxa **Assistència** (controlador: `Presenze.py`) és el registre diari. Cada fila és única per **lloc, persona, data i torn**: dos torns diferents de la mateixa persona el mateix dia estan permesos.

### Camps de la fitxa

| Camp | Descripció |
|------|------------|
| **Lloc** | **Obligatori** |
| **Personal** | Desplegable amb les persones del lloc en la forma «id - Nom Cognom»; a la base de dades es desa el número `id_personale` |
| **Data** | **Obligatòria**: amb la data predeterminada 01/01/2000 el desament es bloqueja |
| **Hora Entrada**, **Hora Sortida** | Format hh:mm; amb totes dues escrites, la fitxa calcula les hores |
| **Hores Ordinàries**, **Hores Extres** | Calculades a partir dels horaris: fins a 8 hores ordinàries, la resta extres. Les hores extres es poden corregir a mà (punt decimal) |
| **Tipus de Jornada** | Desplegable del thesaurus 14.3 |
| **Torn** | Text lliure (p. ex. «Matí», «Tarda») |
| **Àrea de Treball** | Text lliure |
| **Cost Diari** | Euros, calculat a partir de la tarifa de la persona (vegeu més avall) |
| **Notes** | Text lliure |

Com calcula la fitxa les hores i el cost:

- Les **hores** es recalculen quan es **canvia** Hora Entrada o Hora Sortida i se surt del camp (Retorn o Tab). Una sortida anterior a l'entrada compta com un torn que travessa la mitjanit. La fitxa no té camp de pausa: compta l'interval sencer, així que la pausa es treu corregint l'horari
- El **cost** és (hores ordinàries + hores extres × 1,25) × **Tarifa Horària** de la persona (fitxa Personal); si la persona només té **Tarifa Diària**, la tarifa horària és la diària ÷ 8. Es recalcula quan canvien els horaris, quan es corregeixen les hores extres i quan es tria la persona
- Si la persona no té cap tarifa, el cost queda com està
- Navegar pels registres **no** recalcula res: hores i cost desats, també amb versions anteriors, es mantenen fins que no es canvia un horari, les hores extres o la persona

### Botons ràpids

| Botó | Efecte |
|------|--------|
| **Registrar Avui** | Data d'avui, **Tipus de Jornada = «Laborable»**, hora d'entrada = hora actual, 8 hores ordinàries, 0 d'extres, **Torn = «Matí»**; si la persona ja està triada, el cost a partir de la seva tarifa |
| **Vacances** / **Malaltia** / **Permís** | Data d'avui, el tipus de jornada corresponent, horaris buidats, hores i cost a 0 |

El tipus de jornada es pren del thesaurus en l'idioma en ús («Working», «Arbeitstag»… en anglès, alemany…); si el thesaurus és buit s'utilitza el mateix valor predeterminat. Si s'estava consultant un registre, el botó passa primer a un **registre nou** i després l'omple, de manera que el registre consultat no canvia; els quatre botons es comporten igual partint d'un registre nou o d'un de consultat. Després el registre s'ha de desar amb **Desar**.

### Exportació

- **Exportar PDF**: informe A4 apaïsat dels registres actuals (els que es mostren després d'una cerca, o tots), amb nom i cognom en lloc del número de la persona
- **Exportar Excel**: fitxer **CSV** o **Excel (.xlsx)** dels registres actuals; la persona surt com a número `id_personale`

<!-- IMAGE: Fitxa Assistència amb els botons ràpids -->
> **Fig. 7**: La fitxa Assistència amb els botons Registrar Avui, Vacances, Malaltia, Permís

---

## Equipament

La fitxa **Equipament** (controlador: `Attrezzature.py`) és l'inventari de l'obra. Cada element és únic per **lloc i codi d'inventari**.

### Camps de la fitxa

| Secció | Camp | Descripció |
|--------|------|------------|
| Capçalera | **Lloc** | **Obligatori** |
| Identificació | **Codi d'Inventari** | Amb el lloc forma la clau única |
| Identificació | **Nom** | **Obligatori**, s'escriu a mà |
| Identificació | **Categoria** | Desplegable del thesaurus 14.4 |
| Identificació | **Marca**, **Model**, **Número de Sèrie** | Text lliure |
| Propietat i Costos | **Propietat** | Desplegable del thesaurus 14.6 |
| Propietat i Costos | **Data de Compra**, **Cost de Compra**, **Cost Lloguer/Dia** | Dates i imports en euros |
| Estat i Assignació | **Estat** | Desplegable del thesaurus 14.5 |
| Estat i Assignació | **Assignat a** | Número identificador de la persona (id de la fitxa Personal); només accepta números, buit si no està assignat |
| Manteniment | **Últim Manteniment**, **Proper Manteniment** | Calendari |
| A baix | **Notes** | Text lliure |

### Valors de l'estat

| Valor | Efecte al Tauler |
|-------|------------------|
| **En ús** | Comptat a «En Ús» |
| **En manteniment** | Comptat a «En Manteniment» |
| **Fora de servei** | Considerat retirat: cap avís de manteniment |
| **Disponible** | Només al total |

### Avís de manteniment

En obrir un registre, si **Proper Manteniment** és **avui o ja ha passat**, la fitxa mostra un avís «L'equipament '…' necessita manteniment!», excepte per a l'equipament fora de servei. El Tauler, en canvi, compta les dates **anteriors a avui**.

Atenció: un **Proper Manteniment** que no s'ha establert mai es queda al 01/01/2000 i per tant surt com a vençut. Després de cada intervenció cal actualitzar tant l'últim com el proper manteniment.

<!-- IMAGE: Fitxa Equipament amb els camps emplenats -->
> **Fig. 8**: La fitxa Equipament

---

## Pressupost

La fitxa **Pressupost** (controlador: `Budget.py`) té dues pestanyes: **Dades** i **Analítica**.

### Pestanya Dades

| Secció | Camp | Descripció |
|--------|------|------------|
| Capçalera | **Lloc** | **Obligatori** |
| Capçalera | **Any** | **Obligatori** i numèric |
| Partida de Despesa | **Categoria** | Desplegable del thesaurus 14.7; els totals i els gràfics agrupen per aquest valor |
| Partida de Despesa | **Descripció** | Text lliure |
| Partida de Despesa | **Proveïdor**, **Número de Factura** | Text lliure |
| Partida de Despesa | **Data de Despesa** | La utilitza el gràfic mensual de l'Analítica |
| Partida de Despesa | **Data d'Enregistrament** | Referència administrativa |
| Imports | **Import Previst**, **Import Efectiu** | Euros, amb el punt decimal |
| A baix | **Notes** | Text lliure |

Diverses partides poden tenir la mateixa categoria.

### Pestanya Analítica

S'actualitza quan s'obre o amb **Actualitzar Analítica**; el filtre **Any** (buit = tots els anys) restringeix les partides del lloc.

- Quatre requadres: **Total Previst**, **Total Efectiu**, **Desviació** (previst − efectiu: verd si és positiva, vermell si és negativa) i **Ús del Pressupost** (barra verda fins al 100%, vermella per sobre)
- Taula per categoria: previst, efectiu, desviació, percentatge i estat **Sota Pressupost** / **En Pressupost** / **Sobre Pressupost**, amb fila de totals
- Gràfics **Despesa per Categoria**, **Tendència Mensual de Despeses** (per mes de la Data de Despesa) i **Desviació per Categoria**
- **Exportar PDF Analítica**: PDF del resum

### Exemple d'estructura del pressupost

| Categoria | Descripció | Import previst | Import efectiu |
|-----------|------------|:--------------:|:--------------:|
| Personal | Retribucions arqueòlegs | 15000.00 | 12350.00 |
| Personal | Retribucions obrers | 8000.00 | 7200.00 |
| Equipament | Lloguer estació total | 3000.00 | 3000.00 |
| Materials | Lones de cobertura | 500.00 | 480.00 |
| Logística | Carburant | 2000.00 | 1800.00 |
| Documentació | Bosses, etiquetes, fitxes | 300.00 | 250.00 |

<!-- IMAGE: Pestanya Analítica de la fitxa Pressupost -->
> **Fig. 9**: La pestanya Analítica de la fitxa Pressupost

---

## Amidament i càlcul DEM

L'amidament es fa a la pestanya **Amidament** del Tauler i compara **dos DEM** de la mateixa excavació: un d'**abans** i un de **després**.

### Els controls

| Control | Ús |
|---------|----|
| **DEM previ** | Ràster del terreny abans de l'excavació |
| **DEM posterior** | Ràster del terreny després de l'excavació |
| **Capa de polígons** | Opcional: polígon de l'àrea d'intervenció, utilitzat com a **màscara de retall** |
| **Murs / Estructures** | Opcional: polígons de murs i estructures que s'han d'**excloure** del volum |
| **Calcular** | Executa el càlcul |
| **Àrea (m²)**, **Volum (m³)** | Resultats |
| **Desar** | Desa el resultat a l'historial |

Els desplegables llisten les capes ràster i poligonals del projecte QGIS i **es tornen a carregar a cada clic a Calcular**: una capa afegida després d'obrir el tauler es troba de seguida.

### Procediment

1. Carregar a QGIS els dos DEM (mateix sistema de referència)
2. Obrir el **Tauler d'Obra**, pestanya **Amidament**
3. Triar **DEM previ** i **DEM posterior**: han de ser dos ràsters **diferents** (també com a fitxers al disc), si no el càlcul s'atura amb un avís
4. Opcional: triar la **Capa de polígons** i/o **Murs / Estructures**
5. Prémer **Calcular**
6. Llegir l'àrea i el volum; prémer **Desar** per conservar-los a l'historial

### Què calcula

- La diferència és **DEM pre − DEM post** sobre la graella del DEM pre: valors **positius** = terreny tret (excavació), **negatius** = terreny afegit (reompliment)
- **Volum (m³)**: suma dels valors absoluts de la diferència per l'àrea del píxel, és a dir el moviment de terres total (excavació + reompliment)
- **Àrea (m²)**: superfície de les cel·les en què la diferència supera **1 cm**

### Polígon de retall

Amb una **Capa de polígons** triada, tots dos DEM es retallen sobre el polígon **abans** de la diferència, sobre la mateixa graella de píxels del DEM pre (així els dos retalls queden alineats). Els DEM retallats s'afegeixen al projecte. El resultat del retall (fitxers escrits, o el motiu de l'error: CRS diferent, cap intersecció, fitxer no llegible) apareix a la **barra de missatges de QGIS**.

### Murs i estructures

Amb una capa a **Murs / Estructures**, les cel·les cobertes pels polígons dels murs passen a NODATA al ràster de diferència i no entren al volum. La barra de missatges ho confirma (p. ex. `walls masked: muri_trincea_42`).

### Desament a l'historial

El càlcul **no** es desa tot sol: ho fa **Desar**, que registra el lloc, el nom «Calcolo aaaa-mm-dd hh:mm», el tipus `differenza_dem`, els noms dels DEM i del polígon, l'àrea, el volum i la data. L'historial s'actualitza de seguida. Els amidaments de tipus `dem_poligono` desats amb versions anteriors continuen visibles a l'historial, però aquesta modalitat ja no es pot triar: el polígon només serveix de retall.

### Anàlisi de costos

El requadre **Anàlisi de costos**, sota **Desar**, té dos valors per establir:

- **Cost unitari** (€/m³)
- **Productivitat** (m³ per dia)

i tres resultats calculats sobre el volum actual: **Cost total** (volum × cost unitari), **Dies estimats** (volum ÷ productivitat) i **Cost diari** (cost unitari × productivitat). Els dos valors es recorden **per lloc** a la configuració de QGIS (`pyArchInit/site_dashboard/costs/<lloc>/…`) i es tornen a carregar quan es torna a aquell lloc.

### Aplicacions pràctiques

- **Volums d'excavació**: comparant els DEM de dues campanyes s'obté el volum mogut
- **Sectors**: amb el polígon de retall el càlcul es limita a una rasa o a una àrea
- **Estructures**: amb els murs exclosos, el volum és només el de la terra
- **Documentació progressiva**: l'historial registra l'avanç en el temps

<!-- IMAGE: Pestanya Amidament després d'un càlcul -->
> **Fig. 10**: La pestanya Amidament després d'un càlcul, amb àrea, volum i Anàlisi de costos

---

## Visualització 2D i 3D de l'amidament

### Què passa quan prems «Calcular»

1. El ràster de diferència es desa com a GeoTIFF a `<PYARCHINIT_HOME>/site_dashboard/<nom del lloc>/`, on també queden els retalls, el polígon de l'àrea i els fitxers 2DM
2. S'afegeix al projecte dins del grup **«Tauler d'Obra - Amidament»**
3. Rep una rampa de colors divergent centrada en el zero: **vermell** per a l'excavació (valors positius), **blau** per al reompliment (valors negatius), gairebé blanc al voltant del zero
4. Les cel·les amb una variació superior a 1 cm es converteixen en una capa poligonal **«Cut area - <lloc>»** (GeoPackage), amb farciment vermell semitransparent, al mateix grup
5. El mapa s'enquadra sobre l'extensió del càlcul
6. S'activen els botons **Veure 2D**, **Veure 3D** i **Exportar 2DM + 3D**

### Veure 2D

Obre la finestra **«Seccions DEM - Amidament»** (matplotlib):

| Panell | Descripció |
|--------|------------|
| **Diferència DEM (previ - posterior)** | Mapa de calor de la diferència |
| **Distribució desmunt / reblert** | Histograma de les profunditats d'excavació i de les alçades de reompliment |
| **Secció longitudinal (E-O)** | DEM pre i DEM post al llarg d'una fila, amb el volum excavat omplert entre les dues línies |
| **Secció transversal (N-S)** | El mateix al llarg d'una columna |
| **Fila (0 = nord)** / **Columna (0 = oest)** | Desplacen les dues seccions sobre el ràster |
| **Desa PNG** | Desa tota la figura com a imatge |

Si la finestra no es pot obrir, el botó es limita a enquadrar el mapa sobre el ràster de diferència.

<!-- IMAGE: Finestra Seccions DEM amb mapa de calor, histograma i seccions -->
> **Fig. 11**: La finestra de Veure 2D amb mapa de calor, histograma i les dues seccions

### Veure 3D

Obre la **«Vista 3D DEM - Amidament»** triant el primer motor disponible, en aquest ordre:

1. **PyVista** (VTK)
2. **Plotly** en una vista web (cal Qt WebEngine)
3. **Vista 3D de QGIS** (`Qgs3DMapCanvas`), amb el DEM pre com a terreny i la diferència drapejada
4. **matplotlib**, que funciona sempre (a les vores del retall poden aparèixer punxes)

El motor utilitzat, o el motiu pel qual se n'ha saltat un, apareix a la barra de missatges de QGIS. A les finestres PyVista, Plotly i matplotlib hi ha:

| Control | Descripció |
|---------|------------|
| **Mode** | **Previ + Posterior**, **Només diferència**, **Només DEM previ** |
| **Exageració Z** | De 0,1 a 20 (predeterminat 2) |
| **Desa PNG** / **Tanca** | Desa la imatge / tanca |

<!-- IMAGE: Vista 3D en mode Pre + Post -->
> **Fig. 12**: La vista 3D de l'amidament en mode Pre + Post

### Exportar 2DM + 3D

Escriu al disc, a la carpeta del lloc, un fitxer **2DM** per al DEM pre i un per al DEM post (malla regular de quadrilàters; per sobre d'unes **15 000 cel·les** el DEM es remostreja, les cel·les NODATA s'ometen i la malla segueix el retall). Després obre la vista 3D (PyVista, si no Plotly, si no matplotlib). Els fitxers 2DM **no** es carreguen al projecte QGIS: serveixen per a programes externs.

---

## Exportació PDF i CSV del tauler

Els botons són a la pestanya **Exportació**. Cal tenir un lloc seleccionat. El fitxer proposat és `site_dashboard_<lloc>_<any>` a la carpeta de PyArchInit.

### Exportació PDF

Informe A4 amb:

- **Portada** amb lloc, any i data de generació
- **Resum Pressupost** del lloc i de l'any: taula Categoria / Descripció / Pressupostat / Real / Diferència amb total i gràfic de barres per categoria
- **Personal**: llista de les persones del lloc (Nom, Cognom, Rol, Contracte, Email, Tarifa Diària)
- **Inventari d'Equipament**: Codi, Nom, Categoria, Marca, Model, Estat
- **Amidament**: tots els amidaments desats del lloc, amb àrea i volum totals
- **Anàlisi de costos**: cost unitari i productivitat establerts, i per a cada amidament volum, cost, dies i cost diari, amb els totals
- **Estadístiques**: total personal, total equipament, pressupostat, real, variació, nombre d'amidaments, àrea i volum totals, excavació i reompliment, cost total i dies

A les estadístiques **Excavació** suma els volums dels amidaments `differenza_dem` i **Reompliment** els dels altres tipus (els antics `dem_poligono`). El PDF utilitza caràcters Unicode, de manera que mostra correctament les lletres accentuades, el grec, l'àrab, el romanès i el polonès.

### Exportació CSV

- Codificació **UTF-8 amb BOM** i separador **`;`**, perquè Excel l'obri correctament
- Seccions (en l'idioma de QGIS; en català): `=== METADADES ===`, `=== PRESSUPOST ===`, `=== PERSONAL ===`, `=== EQUIPAMENT ===`, `=== AMIDAMENT ===`, `=== ANÀLISI DE COSTOS ===`, `=== RESUM ===`
- El pressupost inclou proveïdor, factura i data; el personal també el telèfon; l'equipament també la propietat
- Els encapçalaments són en l'idioma de QGIS (tots els 11 idiomes)

<!-- IMAGE: PDF exportat des del Tauler -->
> **Fig. 13**: Exemple de PDF exportat des del Tauler d'Obra

---

## Flux de treball recomanat

### Fase inicial (abans de l'excavació)

1. **Configurar el lloc** a la fitxa Lloc de PyArchInit (si encara no hi és)
2. **Introduir el personal** amb rol, contracte i tarifes
3. **Introduir l'equipament** amb estat i dates de manteniment
4. **Definir el pressupost**: les partides previstes per a la campanya, amb l'any i l'import previst

### Fase operativa (durant l'excavació)

1. **Registrar l'assistència cada dia** (Registrar Avui, després Desar)
2. **Actualitzar els imports efectius** del pressupost a mesura que es gasta
3. **Actualitzar l'estat de l'equipament** i els manteniments fets
4. **Consultar el Tauler** per veure'n l'evolució

### Fase de tancament (final de l'excavació)

1. **Calcular els volums** amb l'amidament i desar-los amb **Desar**
2. **Verificar el pressupost final** a la pestanya Analítica
3. **Tancar els contractes**: Data Final i casella Actiu a la fitxa Personal
4. **Exportar** el PDF o el CSV del Tauler

```
Inici campanya          Durant l'excavació         Final campanya
 +-----------+          +----------------+         +-----------+
 | Personal  |   --->   | Assistència    |   --->  | Amidament |
 | Equipam.  |          | (diària)       |         |           |
 | Pressup.  |          | Pressupost     |         | Pressup.  |
 | (previst) |          | (efectiu)      |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Tauler d'Obra
                        (seguiment continu)
```

---

## Resolució de problemes

### El tauler no mostra dades

- Verificar el **lloc** seleccionat i prémer **Actualitzar**
- Per al pressupost, verificar també l'**any**: el resum només té en compte les partides d'aquell any
- A PostgreSQL, si apareix «Acces Denegat», cal el rol admin o responsabile

### «Presents» es queda a zero

- El tipus de jornada ha de ser «Laborable» o «Desplaçament» (o un equivalent en els altres idiomes); un valor diferent escrit a mà no es compta
- «Permís» i «Descans» no es compten com a assistències

### El gràfic de sectors del pressupost és buit

- El gràfic utilitza els **imports efectius**: cal almenys una partida del lloc i de l'any amb un import efectiu superior a zero

### Avisos de manteniment inesperats

- Un **Proper Manteniment** que no s'ha establert mai es queda al 01/01/2000 i surt com a vençut: establir la data real
- Per a un equipament que ja no s'utilitza, establir l'estat **Fora de servei**

### El càlcul DEM s'atura

- «Select both DEM layers»: triar tots dos DEM
- El DEM pre i el DEM post són la mateixa capa o el mateix fitxer: triar dos ràsters diferents
- El retall no s'aplica: llegir el motiu a la barra de missatges de QGIS (CRS diferent dels DEM, polígon que no toca els ràsters)

### La persona no apareix al desplegable Personal de l'Assistència

- El desplegable només mostra les persones del **lloc** seleccionat a la fitxa Assistència

---

## Preguntes freqüents

### El mòdul funciona tant amb PostgreSQL com amb SQLite?

**Sí.** Les taules i els valors del thesaurus els crea l'actualització de la base de dades en tots dos. A PostgreSQL l'accés es pot limitar per rol (vegeu [Accés al mòdul](#accés-al-mòdul)).

### Puc gestionar diverses obres?

**Sí.** Cada registre pertany a un lloc; el Tauler mostra el lloc seleccionat.

### El pressupost està vinculat als costos del personal?

No. El pressupost ve de la fitxa Pressupost, el cost del personal de la suma dels costos diaris de l'Assistència. Per comparar-los convé una partida de pressupost de la categoria «Personal».

### Es poden personalitzar les categories del pressupost?

**Sí.** Es poden afegir valors al thesaurus 14.7 o escriure una categoria a mà. Utilitzar sempre els mateixos termes fa llegibles els totals i els gràfics.

### Els càlculs de l'amidament es perden en tancar QGIS?

Els amidaments desats amb **Desar** queden a la base de dades; els ràsters i els polígons queden a la carpeta `site_dashboard` del lloc. Un càlcul no desat no apareix a l'historial.

### Puc eliminar un amidament de l'historial?

No des del Tauler. Els amidaments són files de la taula `computo_metrico_table` i es poden eliminar amb una consulta SQL.

---

*Documentació PyArchInit - Gestió d'Obra*
*Versió: 5.31*
*Última actualització: Desembre 2026*
