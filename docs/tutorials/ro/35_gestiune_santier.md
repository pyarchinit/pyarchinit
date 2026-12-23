# PyArchInit - Gestiune Santier

## Cuprins
1. [Introducere](#introducere)
2. [Accesarea modulului](#accesarea-modulului)
3. [Panou Șantier (Dashboard)](#panou-șantier-dashboard)
4. [Fișa Personal](#fișa-personal)
5. [Fișa Prezențe](#fișa-prezențe)
6. [Fișa Echipamente](#fișa-echipamente)
7. [Fișa Buget](#fișa-buget)
8. [Măsurători și calcul DEM](#măsurători-și-calcul-dem)
9. [Vizualizarea 2D și 3D a măsurătorilor](#vizualizarea-2d-și-3d-a-măsurătorilor)
10. [Export PDF și CSV al panoului](#export-pdf-și-csv-al-panoului)
11. [Flux de lucru recomandat](#flux-de-lucru-recomandat)
12. [Depanare](#depanare)
13. [Întrebări frecvente](#întrebări-frecvente)

---

## Introducere

Modulul **Gestiune Șantier** reunește instrumentele pentru partea operativă și administrativă a unei săpături: personal, prezențe zilnice, echipamente, buget și măsurătorile volumelor săpate pornind de la două DEM-uri. Datele se află în baza de date PyArchInit (PostgreSQL sau SQLite) împreună cu cele de săpătură, iar fiecare înregistrare aparține unui **sit**.

<!-- VIDEO: Introduzione al modulo Gestione Cantiere -->
> **Video Tutorial**: [Inserați link-ul video de introducere în Gestiune Șantier]

### Componentele modulului

Modulul este alcătuit din cinci ferestre:

| Fereastră | Descriere | Tabel |
|-----------|-----------|-------|
| **Panou Șantier** | Rezumatul bugetului, personalului și echipamentelor, măsurători, export PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (citire și istoric) |
| **Personal** | Datele de identificare și contractuale ale persoanelor de pe șantier | `personale_table` |
| **Prezențe** | Registrul zilnic al prezențelor, concediilor, bolilor și orelor lucrate | `presenze_table` |
| **Echipamente** | Inventarul echipamentelor cu stare, atribuire și întreținere | `attrezzature_table` |
| **Buget** | Articole de cheltuială pe an cu sume planificate și efective, plus o filă de analiză | `budget_table` |

### Vocabulare (thesaurus)

Listele derulante principale ale fișelor se completează din **Thesaurus** cu codurile **14.1–14.7**. O bază de date nouă nu are intrări: cele de exemplu, în 11 limbi, se află doar în baza de date de exemplu `pyarchinit_db.sqlite`, iar fiecare proiect le folosește, le modifică sau le scrie pe ale sale. Fișa le afișează pe cele din limba QGIS, apoi pe cele care există doar în altă limbă. Listele sunt editabile: se poate scrie și o valoare de mână.

| Cod | Câmp | Valori implicite (română) |
|-----|------|---------------------------|
| **14.1** | Personal › Rol | Director, Responsabil zonă, Arheolog, Tehnician, Muncitor, Restaurator, Topograf, Desenator, Fotograf, Student |
| **14.2** | Personal › Tip Contract | Nedeterminat, Determinat, Colaborare, Liber profesionist, Voluntar, Stagiu |
| **14.3** | Prezențe › Tip Zi | Lucrătoare, Concediu, Boală, Permisiune, Odihnă, Deplasare |
| **14.4** | Echipamente › Categorie | Utilaj, Instrument topografic, Echipament fotografic, Unealtă manuală, Echipament de siguranță, Echipament de laborator, Vehicul |
| **14.5** | Echipamente › Stare | În utilizare, În mentenanță, Scos din uz, Disponibil |
| **14.6** | Echipamente › Proprietate | Propriu, Închiriere, Comodat, Împrumut |
| **14.7** | Buget › Categorie | Personal, Materiale, Echipamente, Logistică, Documentație, Laborator, Altele |

---

## Accesarea modulului

### Din bara de instrumente

Modulul are o bară de instrumente proprie, **„pyArchInit - Gestione Cantiere”**, cu cinci pictograme (împărțite în trei grupuri). Pictogramele au numele în română:

1. **Panou Șantier** -- deschide panoul de rezumat
2. **Personal** -- deschide fișa personalului
3. **Prezențe** -- deschide fișa prezențelor
4. **Echipamente** -- deschide fișa echipamentelor
5. **Buget** -- deschide fișa bugetului

<!-- IMAGE: Barra degli strumenti Gestione Cantiere con le 5 icone -->
> **Fig. 1**: Cele cinci pictograme ale barei „pyArchInit - Gestione Cantiere”

### Din meniu

Aceleași cinci intrări se găsesc în meniul **Plugin-uri › pyArchInit - Archaeological GIS Tools**.

### Permisiuni

Cu o bază de date **SQLite** accesul este întotdeauna liber. Cu **PostgreSQL**, dacă există tabelul utilizatorilor PyArchInit (`pyarchinit_users`), cele cinci ferestre se deschid numai pentru utilizatorii activi cu rolul **admin** sau **responsabile** și pentru superutilizatorul `postgres`; celorlalți li se afișează mesajul **„Acces Refuzat”**. Un utilizator care nu apare în tabel, sau o bază de date fără acest tabel, are acces liber.

---

## Panou Șantier (Dashboard)

**Panoul Șantier** (controller: `Cantiere.py`, titlul ferestrei „pyArchInit - Panou Șantier”) este tabloul de bord al modulului. Nu se completează: citește datele celorlalte fișe.

### Antet: Sit, An, Actualizează

Sus, mereu vizibile, se află:

| Control | Funcționare |
|---------|-------------|
| **Sit** | Lista siturilor din fișa Sit. Dacă în configurare este setat un sit de lucru, acesta este selectat la deschidere |
| **An** | Anul curent și cei nouă anteriori. Este valabil **numai pentru buget**: personalul, echipamentele și istoricul măsurătorilor nu depind de an |
| **Actualizează** | Recitește datele din baza de date |

La schimbarea sitului sau a anului panoul se actualizează singur.

### Cele trei file

| Filă | Conținut |
|------|----------|
| **Rezumat** | Sus **Rezumat Buget**; dedesubt, alăturate, rezumatele **Personal** și **Echipamente** |
| **Măsurători** | Alegerea DEM-urilor și a poligoanelor, **Calculează**, suprafață și volum, **Salvează**, caseta **Analiza costurilor**, butoanele **Vezi 2D**, **Vezi 3D**, **Export 2DM + 3D** și tabelul istoricului măsurătorilor |
| **Export** | Butoanele **Export PDF** și **Export CSV** |

<!-- IMAGE: Linguette Riepilogo / Computo Metrico / Esportazione della Dashboard Cantiere -->
> **Fig. 2**: Panoul Șantier cu antetul Sit / An / Actualizează și cele trei file

### Rezumat Buget

Ia în considerare articolele de buget ale sitului și anului selectate:

- **Planificat**: suma sumelor planificate
- **Cheltuit**: suma sumelor efective
- **Bara de progres**: procentul cheltuit din planificat (se oprește la 100%; la zero dacă nu există un planificat)
- **Graficul circular „Buget pe Categorie”**: sumele **efective** grupate pe categorii (Plotly dacă este disponibil, altfel matplotlib). Articolele fără categorie ajung în „Other”. Dacă niciun articol nu are o sumă efectivă, graficul nu este desenat

<!-- IMAGE: Riepilogo budget con barra di avanzamento e grafico a torta -->
> **Fig. 3**: Rezumatul bugetului cu bara de progres și graficul pe categorii

### Rezumat Personal

Citește fișa Prezențe a sitului:

| Indicator | Cum se calculează |
|-----------|-------------------|
| **Prezenți** | Rânduri cu un tip de zi lucrată: „Lucrătoare” sau „Deplasare” (și echivalentele lor în celelalte limbi, plus valorile din versiunile anterioare, precum „Ordinaria”, „Mezza giornata”, „Formazione”) |
| **Concediu** | Rânduri cu tipul de zi „Concediu” |
| **Medical** | Rânduri cu tipul de zi „Boală” |
| **Ore Totale** | Suma orelor normale și suplimentare din luna curentă |
| **Cost Total** | Suma costurilor zilnice din luna curentă |

Comparația nu face diferența între majuscule și minuscule. „Permisiune” și „Odihnă” nu intră în niciun contor. Atenție la două soluții de rezervă:

- **Prezenți / Concediu / Medical** numără prezențele **de azi**; dacă azi nu există nicio înregistrare, numără **toate** înregistrările sitului.
- **Ore Totale / Cost Total** însumează **luna curentă**; dacă în lună nu există nimic, însumează **toate** înregistrările sitului.

<!-- IMAGE: Riepilogo personale della dashboard -->
> **Fig. 4**: Rezumatul personalului în Panoul Șantier

### Rezumat Echipamente

| Indicator | Cum se calculează |
|-----------|-------------------|
| **Total** | Toate echipamentele sitului |
| **În Uz** | Starea „În utilizare” (și echivalentele în celelalte limbi) |
| **În Întreținere** | Starea „În mentenanță” |
| **Avertizare întreținere** | Cu roșu **„⚠ N întrețineri restante!”** dacă există echipamente cu **Următoarea Întreținere** anterioară zilei de azi; altfel cu verde **„Nicio restanță”** |

Echipamentele **scoase din uz** („Scos din uz”, precum și valorile echivalente ale altor limbi și versiuni, de ex. „Fuori servizio”, „Dismessa”, „Fuori uso”) nu generează avertizarea. Stările „Scos din uz” și „Disponibil” nu au un contor propriu: intră doar în **Total**.

<!-- IMAGE: Riepilogo attrezzature con avviso di manutenzione scaduta -->
> **Fig. 5**: Rezumatul echipamentelor cu avertizarea întreținerilor depășite

### Istoricul măsurătorilor

În partea de jos a filei **Măsurători** un tabel enumeră măsurătorile **salvate** pentru sit, cu coloanele **Data**, **Tip**, **Suprafață (m²)**, **Volum (m³)** și **Note**. Calculul și salvarea sunt descrise în secțiunea [Măsurători și calcul DEM](#măsurători-și-calcul-dem).

---

## Fișa Personal

Fișa **Personal** (controller: `Personale.py`) conține datele persoanelor de pe șantier. Are bara de instrumente DBMS standard a PyArchInit (navigare, înregistrare nouă, salvare, ștergere, căutare, ordonare, afișare toate).

### Câmpurile fișei

| Secțiune | Câmp | Descriere |
|----------|------|-----------|
| Antet | **Sit** | Situl șantierului. **Obligatoriu** |
| Date Personale | **Prenume**, **Nume** | **Obligatorii** |
| Date Personale | **Rol** | Listă din thesaurus 14.1 |
| Date Personale | **Calificare** | Titlu profesional, text liber |
| Date Personale | **CNP** | Împreună cu situl formează cheia unică: nu pot exista două persoane cu același cod în același sit |
| Date Personale | **Email**, **Telefon**, **Adresă** | Contacte |
| Date Personale | **Data Nașterii** | Calendar |
| Contract | **Tip Contract** | Listă din thesaurus 14.2 |
| Contract | **Data Început**, **Data Sfârșit** | Perioada contractului |
| Contract | **Tarif Orar** | Euro pe oră; fișa Prezențe îl folosește pentru a calcula costul zilei |
| Contract | **Tarif Zilnic** | Euro pe zi; fișa Prezențe îl folosește (÷ 8 ore) dacă lipsește tariful orar; apare în lista personalului din exporturile Panoului |
| Contract | **IBAN** | Dată administrativă |
| Stare | **Activ** | Casetă: bifată = în serviciu. Este doar o informație, nu filtrează celelalte fișe |
| Jos | **Note** | Text liber |

Datele care nu se setează rămân la **01/01/2000** și sunt salvate așa. Sumele se scriu cu punct zecimal; o valoare nenumerică este ignorată.

<!-- IMAGE: Scheda Personale con i campi compilati -->
> **Fig. 6**: Fișa Personal

---

## Fișa Prezențe

Fișa **Prezențe** (controller: `Presenze.py`) este registrul zilnic. Fiecare rând este unic pentru **sit, persoană, dată și tură**: două ture diferite ale aceleiași persoane în aceeași zi sunt permise.

### Câmpurile fișei

| Câmp | Descriere |
|------|-----------|
| **Sit** | **Obligatoriu** |
| **Personal** | Listă cu persoanele sitului în forma „id - Prenume Nume”; în baza de date se salvează numărul `id_personale` |
| **Data** | **Obligatorie**: cu data implicită 01/01/2000 salvarea este blocată |
| **Ora Intrare**, **Ora Ieșire** | Format hh:mm; când sunt scrise amândouă, fișa calculează orele |
| **Ore Normale**, **Ore Suplimentare** | Calculate din ore: până la 8 ore normale, restul suplimentare. Orele suplimentare se pot corecta de mână (punct zecimal) |
| **Tip Zi** | Listă din thesaurus 14.3 |
| **Tură** | Text liber (de ex. „Dimineață”, „După-amiază”) |
| **Zona de Lucru** | Text liber |
| **Cost Zilnic** | Euro, calculat din tariful persoanei (vezi mai jos) |
| **Note** | Text liber |

Cum calculează fișa orele și costul:

- **Orele** se recalculează când se **modifică** Ora Intrare sau Ora Ieșire și se iese din câmp (Enter sau Tab). O ieșire anterioară intrării contează ca tură peste miezul nopții. Fișa nu are un câmp pentru pauză: contează intervalul întreg, deci pauza se scade corectând ora
- **Costul** este (ore normale + ore suplimentare × 1,25) × **Tarif Orar** al persoanei (fișa Personal); dacă persoana are doar **Tarif Zilnic**, tariful orar este cel zilnic ÷ 8. Se recalculează când se schimbă orele, când se corectează orele suplimentare și când se alege persoana
- Dacă persoana nu are niciun tarif, costul rămâne neschimbat
- Navigarea prin înregistrări **nu** recalculează nimic: orele și costul salvate, inclusiv cu versiuni anterioare, rămân până când se schimbă o oră, orele suplimentare sau persoana

### Butoane rapide

| Buton | Efect |
|-------|-------|
| **Înregistrează Azi** | Data de azi, **Tip Zi = „Lucrătoare”**, ora de intrare = ora curentă, 8 ore normale, 0 suplimentare, **Tură = „Dimineață”**; dacă persoana este deja aleasă, costul din tariful ei |
| **Concediu** / **Concediu Medical** / **Permisie** | Data de azi, tipul de zi corespunzător, orele golite, ore și cost la 0 |

Tipul de zi este luat din thesaurus în limba folosită („Working”, „Arbeitstag”… în engleză, germană…); dacă thesaurus-ul este gol se folosește aceeași valoare implicită. Dacă se consulta o înregistrare, butonul trece mai întâi la o **înregistrare nouă** și apoi o completează, deci înregistrarea consultată nu se schimbă; cele patru butoane se comportă la fel pornind de la o înregistrare nouă sau de la una consultată. Înregistrarea trebuie apoi salvată cu **Salvare**.

### Export

- **Export PDF**: raport A4 orizontal al înregistrărilor curente (cele afișate după o căutare, sau toate), cu prenumele și numele în locul numărului persoanei
- **Export Excel**: fișier **CSV** sau **Excel (.xlsx)** al înregistrărilor curente; persoana apare ca număr `id_personale`

<!-- IMAGE: Scheda Presenze con i pulsanti rapidi -->
> **Fig. 7**: Fișa Prezențe cu butoanele Înregistrează Azi, Concediu, Concediu Medical, Permisie

---

## Fișa Echipamente

Fișa **Echipamente** (controller: `Attrezzature.py`) este inventarul șantierului. Fiecare echipament este unic pentru **sit și cod de inventar**.

### Câmpurile fișei

| Secțiune | Câmp | Descriere |
|----------|------|-----------|
| Antet | **Sit** | **Obligatoriu** |
| Identificare | **Cod Inventar** | Împreună cu situl formează cheia unică |
| Identificare | **Nume** | **Obligatoriu**, se scrie de mână |
| Identificare | **Categorie** | Listă din thesaurus 14.4 |
| Identificare | **Marcă**, **Model**, **Număr Serie** | Text liber |
| Proprietate și Costuri | **Proprietate** | Listă din thesaurus 14.6 |
| Proprietate și Costuri | **Data Achiziției**, **Cost Achiziție**, **Cost Închiriere/Zi** | Date și sume în euro |
| Stare și Atribuire | **Stare** | Listă din thesaurus 14.5 |
| Stare și Atribuire | **Atribuit la** | Numărul de identificare al persoanei (id-ul din fișa Personal); acceptă doar cifre, gol dacă nu este atribuit |
| Întreținere | **Ultima Întreținere**, **Următoarea Întreținere** | Calendar |
| Jos | **Note** | Text liber |

### Valorile stării

| Valoare | Efect în Panou |
|---------|----------------|
| **În utilizare** | Numărat în „În Uz” |
| **În mentenanță** | Numărat în „În Întreținere” |
| **Scos din uz** | Considerat scos din uz: nicio avertizare de întreținere |
| **Disponibil** | Doar în total |

### Avertizarea de întreținere

La deschiderea unei înregistrări, dacă **Următoarea Întreținere** este **azi sau deja trecută**, fișa afișează avertizarea „Echipamentul '…' necesită întreținere!”, cu excepția echipamentelor scoase din uz. Panoul numără în schimb datele **anterioare zilei de azi**.

Atenție: o **Următoarea Întreținere** niciodată setată rămâne la 01/01/2000 și deci apare depășită. După fiecare intervenție actualizați atât ultima, cât și următoarea întreținere.

<!-- IMAGE: Scheda Attrezzature con i campi compilati -->
> **Fig. 8**: Fișa Echipamente

---

## Fișa Buget

Fișa **Buget** (controller: `Budget.py`) are două file: **Date** și **Analiză**.

### Fila Date

| Secțiune | Câmp | Descriere |
|----------|------|-----------|
| Antet | **Sit** | **Obligatoriu** |
| Antet | **An** | **Obligatoriu** și numeric |
| Articol de Cheltuială | **Categorie** | Listă din thesaurus 14.7; totalurile și graficele grupează după această valoare |
| Articol de Cheltuială | **Descriere** | Text liber |
| Articol de Cheltuială | **Furnizor**, **Număr Factură** | Text liber |
| Articol de Cheltuială | **Data Cheltuielii** | Folosită de graficul lunar din Analiză |
| Articol de Cheltuială | **Data Înregistrării** | Referință administrativă |
| Sume | **Sumă Planificată**, **Sumă Efectivă** | Euro, cu punct zecimal |
| Jos | **Note** | Text liber |

Mai multe articole pot avea aceeași categorie.

### Fila Analiză

Se actualizează când este deschisă sau cu **Actualizare Analiză**; filtrul **An** (gol = toți anii) restrânge articolele sitului.

- Patru casete: **Total Planificat**, **Total Efectiv**, **Abatere** (planificat − efectiv: verde dacă este pozitivă, roșu dacă este negativă) și **Utilizare Buget** (bară verde până la 100%, roșie peste)
- Tabel pe categorii: planificat, efectiv, abatere, procent și starea **Sub Buget** / **În Buget** / **Peste Buget**, cu rând de totaluri
- Graficele **Cheltuieli pe Categorie**, **Tendința Lunară a Cheltuielilor** (pe luna din Data Cheltuielii) și **Abatere pe Categorie**
- **Exportare PDF Analiză**: PDF al rezumatului

### Exemplu de structură a bugetului

| Categorie | Descriere | Sumă planificată | Sumă efectivă |
|-----------|-----------|:----------------:|:-------------:|
| Personal | Onorarii arheologi | 15000.00 | 12350.00 |
| Personal | Onorarii muncitori | 8000.00 | 7200.00 |
| Echipamente | Închiriere stație totală | 3000.00 | 3000.00 |
| Materiale | Prelate de acoperire | 500.00 | 480.00 |
| Logistică | Combustibil | 2000.00 | 1800.00 |
| Documentație | Pungi, etichete, fișe | 300.00 | 250.00 |

<!-- IMAGE: Linguetta Analisi della scheda Budget -->
> **Fig. 9**: Fila Analiză a fișei Buget

---

## Măsurători și calcul DEM

Măsurătorile se fac în fila **Măsurători** a Panoului și compară **două DEM-uri** ale aceleiași săpături: unul **înainte** și unul **după**.

### Controalele

| Control | Utilizare |
|---------|-----------|
| **DEM inițial** | Rasterul terenului înainte de săpătură |
| **DEM final** | Rasterul terenului după săpătură |
| **Strat poligon** | Opțional: poligonul zonei de intervenție, folosit ca **mască de decupare** |
| **Ziduri / Structuri** | Opțional: poligoanele zidurilor și structurilor de **exclus** din volum |
| **Calculează** | Execută calculul |
| **Suprafață (m²)**, **Volum (m³)** | Rezultate |
| **Salvează** | Salvează rezultatul în istoric |

Listele enumeră straturile raster și poligonale ale proiectului QGIS și se **reîncarcă la fiecare clic pe Calculează**: un strat adăugat după deschiderea panoului apare imediat.

### Procedura

1. Încărcați în QGIS cele două DEM-uri (același sistem de referință)
2. Deschideți **Panoul Șantier**, fila **Măsurători**
3. Alegeți **DEM inițial** și **DEM final**: trebuie să fie două rastere **diferite** (inclusiv ca fișiere pe disc), altfel calculul se oprește cu o avertizare
4. Opțional: alegeți **Strat poligon** și/sau **Ziduri / Structuri**
5. Apăsați **Calculează**
6. Citiți suprafața și volumul; apăsați **Salvează** pentru a le păstra în istoric

### Ce calculează

- Diferența este **DEM pre − DEM post** pe grila DEM-ului pre: valori **pozitive** = teren îndepărtat (săpătură), **negative** = teren adăugat (umplutură)
- **Volum (m³)**: suma valorilor absolute ale diferenței înmulțită cu suprafața pixelului, adică mișcarea totală de pământ (săpătură + umplutură)
- **Suprafață (m²)**: suprafața celulelor în care diferența depășește **1 cm**

### Poligonul de decupare

Cu un **Strat poligon** ales, ambele DEM-uri sunt decupate pe poligon **înainte** de diferență, pe aceeași grilă de pixeli a DEM-ului pre (astfel cele două decupaje rămân aliniate). DEM-urile decupate sunt adăugate în proiect. Rezultatul decupării (fișierele scrise, sau motivul eșecului: CRS diferit, nicio intersecție, fișier ilizibil) apare în **bara de mesaje a QGIS**.

### Ziduri și structuri

Cu un strat în **Ziduri / Structuri**, celulele acoperite de poligoanele zidurilor devin NODATA în rasterul diferenței și nu intră în volum. Bara de mesaje confirmă acest lucru (de ex. `walls masked: muri_trincea_42`).

### Salvarea în istoric

Calculul **nu** se salvează singur: o face **Salvează**, care înregistrează situl, numele „Calcolo aaaa-ll-zz hh:mm”, tipul `differenza_dem`, numele DEM-urilor și al poligonului, suprafața, volumul și data. Istoricul se actualizează imediat. Măsurătorile de tip `dem_poligono` salvate cu versiuni anterioare rămân vizibile în istoric, dar acest mod nu mai poate fi ales: poligonul servește doar la decupare.

### Analiza costurilor

Caseta **Analiza costurilor**, sub **Salvează**, are două valori de setat:

- **Cost unitar** (€/m³)
- **Productivitate** (m³ pe zi)

și trei rezultate calculate pe volumul curent: **Cost total** (volum × cost unitar), **Zile estimate** (volum ÷ productivitate) și **Cost zilnic** (cost unitar × productivitate). Cele două valori sunt memorate **pentru fiecare sit** în setările QGIS (`pyArchInit/site_dashboard/costs/<sit>/…`) și reîncărcate când reveniți la acel sit.

### Aplicații practice

- **Volume de săpătură**: comparând DEM-urile a două campanii se obține volumul mișcat
- **Sectoare**: cu poligonul de decupare calculul se limitează la o tranșee sau o zonă
- **Structuri**: cu zidurile excluse, volumul este doar cel al pământului
- **Documentare progresivă**: istoricul înregistrează avansarea în timp

<!-- IMAGE: Linguetta Computo Metrico dopo un calcolo -->
> **Fig. 10**: Fila Măsurători după un calcul, cu suprafață, volum și Analiza costurilor

---

## Vizualizarea 2D și 3D a măsurătorilor

### Ce se întâmplă când apăsați „Calculează”

1. Rasterul diferenței este salvat ca GeoTIFF în `<PYARCHINIT_HOME>/site_dashboard/<nume sit>/`, unde rămân și decupajele, poligonul zonei și fișierele 2DM
2. Este adăugat în proiect în grupul **„Panou Șantier - Măsurători”**
3. Primește o rampă de culori divergentă centrată pe zero: **roșu** pentru săpătură (valori pozitive), **albastru** pentru umplutură (valori negative), aproape alb în jurul lui zero
4. Celulele cu variație peste 1 cm devin un strat poligonal **„Cut area - <sit>”** (GeoPackage), cu umplere roșie semitransparentă, în același grup
5. Harta se încadrează pe extinderea calculului
6. Se activează butoanele **Vezi 2D**, **Vezi 3D** și **Export 2DM + 3D**

### Vezi 2D

Deschide fereastra **„Secțiuni DEM - Măsurători”** (matplotlib):

| Panou | Descriere |
|-------|-----------|
| **Diferență DEM (inițial - final)** | Hartă termică a diferenței |
| **Distribuție săpătură / umplutură** | Histograma adâncimilor de săpătură și a înălțimilor de umplutură |
| **Secțiune longitudinală (E-V)** | DEM pre și DEM post de-a lungul unui rând, cu volumul săpat umplut între cele două linii |
| **Secțiune transversală (N-S)** | Același lucru de-a lungul unei coloane |
| **Rând (0 = nord)** / **Coloană (0 = vest)** | Mută cele două secțiuni pe raster |
| **Salvează PNG** | Salvează întreaga figură ca imagine |

Dacă fereastra nu se poate deschide, butonul doar încadrează harta pe rasterul diferenței.

<!-- IMAGE: Finestra Sezioni DEM con mappa di calore, istogramma e sezioni -->
> **Fig. 11**: Fereastra Vezi 2D cu harta termică, histograma și cele două secțiuni

### Vezi 3D

Deschide **„Vizualizare 3D DEM - Măsurători”** alegând primul motor disponibil, în ordine:

1. **PyVista** (VTK)
2. **Plotly** într-o vizualizare web (necesită Qt WebEngine)
3. **Vizualizarea 3D a QGIS** (`Qgs3DMapCanvas`), cu DEM-ul pre ca teren și diferența drapată
4. **matplotlib**, care funcționează întotdeauna (la marginile decupajului pot apărea vârfuri)

Motorul folosit, sau motivul pentru care unul a fost sărit, apare în bara de mesaje a QGIS. În ferestrele PyVista, Plotly și matplotlib există:

| Control | Descriere |
|---------|-----------|
| **Mod** | **Inițial + Final**, **Doar diferența**, **Doar DEM inițial** |
| **Exagerare Z** | De la 0,1 la 20 (implicit 2) |
| **Salvează PNG** / **Închide** | Salvează imaginea / închide |

<!-- IMAGE: Vista 3D in modalità Pre + Post -->
> **Fig. 12**: Vizualizarea 3D a măsurătorii în modul Pre + Post

### Export 2DM + 3D

Scrie pe disc, în dosarul sitului, un fișier **2DM** pentru DEM-ul pre și unul pentru DEM-ul post (rețea regulată de patrulatere; peste aproximativ **15 000 de celule** DEM-ul este reeșantionat, celulele NODATA sunt sărite și rețeaua urmează decupajul). Apoi deschide vizualizarea 3D (PyVista, altfel Plotly, altfel matplotlib). Fișierele 2DM **nu** sunt încărcate în proiectul QGIS: servesc pentru programe externe.

---

## Export PDF și CSV al panoului

Butoanele se află în fila **Export** („Export panou:”). Este necesar un sit selectat. Fișierul propus este `site_dashboard_<sit>_<an>` în dosarul PyArchInit.

### Export PDF

Raport A4 cu:

- **Copertă** cu situl, anul și data generării
- **Rezumat Buget** al sitului și anului: tabel Categorie / Descriere / Planificat / Realizat / Diferență cu total și grafic cu bare pe categorii
- **Personal**: lista persoanelor sitului (Nume, Prenume, Rol, Contract, Email, Tarif Zilnic)
- **Inventar Echipamente**: Cod, Nume, Categorie, Marcă, Model, Stare
- **Măsurători**: toate măsurătorile salvate ale sitului, cu suprafața și volumul totale
- **Analiza costurilor**: costul unitar și productivitatea setate, iar pentru fiecare măsurătoare volum, cost, zile și cost zilnic, cu totalurile
- **Statistici**: total personal, total echipamente, planificat, realizat, variație, număr de măsurători, suprafața și volumul totale, săpătură și umplutură, cost total și zile

În statistici **Săpare** însumează volumele măsurătorilor `differenza_dem`, iar **Umplere** pe cele ale celorlalte tipuri (vechile `dem_poligono`). PDF-ul folosește caractere Unicode, deci redă corect literele accentuate, greaca, araba, româna și poloneza.

### Export CSV

- Codificare **UTF-8 cu BOM** și separator **`;`**, astfel încât Excel îl deschide corect
- Secțiuni (în limba QGIS; în română): `=== METADATE ===`, `=== BUGET ===`, `=== PERSONAL ===`, `=== ECHIPAMENTE ===`, `=== MĂSURĂTORI ===`, `=== ANALIZA COSTURILOR ===`, `=== REZUMAT ===`
- Bugetul include furnizorul, factura și data; personalul și telefonul; echipamentele și proprietatea
- Antetele sunt în limba QGIS (toate cele 11 limbi)

<!-- IMAGE: PDF esportato dal Cruscotto -->
> **Fig. 13**: Exemplu de PDF exportat din Panoul Șantier

---

## Flux de lucru recomandat

### Faza inițială (înainte de săpătură)

1. **Configurați situl** în fișa Sit a PyArchInit (dacă nu există deja)
2. **Introduceți personalul** cu rol, contract și tarife
3. **Introduceți echipamentele** cu stare și date de întreținere
4. **Definiți bugetul**: articolele planificate pentru campanie, cu anul și suma planificată

### Faza operativă (în timpul săpăturii)

1. **Înregistrați prezențele în fiecare zi** (Înregistrează Azi, apoi Salvare)
2. **Actualizați sumele efective** ale bugetului pe măsură ce se cheltuie
3. **Actualizați starea echipamentelor** și întreținerile efectuate
4. **Consultați Panoul** pentru evoluție

### Faza de încheiere (sfârșitul săpăturii)

1. **Calculați volumele** cu măsurătorile și salvați-le cu **Salvează**
2. **Verificați bugetul final** în fila Analiză
3. **Închideți contractele**: Data Sfârșit și caseta Activ în fișa Personal
4. **Exportați** PDF-ul sau CSV-ul Panoului

```
Început campanie        În timpul săpăturii        Sfârșit campanie
 +-----------+          +----------------+         +-----------+
 | Personal  |   --->   | Prezențe       |   --->  | Măsurători|
 | Echipam.  |          | (zilnice)      |         | volume    |
 | Buget     |          | Buget          |         | Buget     |
 |(planific.)|          | (efectiv)      |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Panou Șantier
                        (monitorizare continuă)
```

---

## Depanare

### Panoul nu afișează date

- Verificați **situl** selectat și apăsați **Actualizează**
- Pentru buget verificați și **anul**: rezumatul ia în considerare doar articolele din acel an
- Pe PostgreSQL, dacă apare „Acces Refuzat”, este necesar rolul admin sau responsabile

### „Prezenți” rămâne la zero

- Tipul de zi trebuie să fie „Lucrătoare” sau „Deplasare” (sau un echivalent în celelalte limbi); o valoare diferită scrisă de mână nu este numărată
- „Permisiune” și „Odihnă” nu sunt numărate ca prezențe

### Graficul circular al bugetului este gol

- Graficul folosește **sumele efective**: este necesar cel puțin un articol al sitului și anului cu sumă efectivă mai mare decât zero

### Avertizări de întreținere neașteptate

- O **Următoarea Întreținere** niciodată setată rămâne la 01/01/2000 și apare depășită: setați data reală
- Pentru un echipament care nu mai este folosit setați starea **Scos din uz**

### Calculul DEM se oprește

- „Select both DEM layers”: alegeți ambele DEM-uri
- DEM pre și DEM post sunt același strat sau același fișier: alegeți două rastere diferite
- Decuparea nu este aplicată: citiți motivul în bara de mesaje a QGIS (CRS diferit de cel al DEM-urilor, poligon care nu atinge rasterele)

### Persoana nu apare în lista Personal din Prezențe

- Lista afișează doar persoanele **sitului** selectat în fișa Prezențe

---

## Întrebări frecvente

### Modulul funcționează atât cu PostgreSQL, cât și cu SQLite?

**Da.** Tabelele și valorile thesaurus-ului sunt create de actualizarea bazei de date pe ambele. Pe PostgreSQL accesul poate fi limitat după rol (vezi [Accesarea modulului](#accesarea-modulului)).

### Pot gestiona mai multe șantiere?

**Da.** Fiecare înregistrare aparține unui sit; Panoul afișează situl selectat.

### Bugetul este legat de costurile personalului?

Nu. Bugetul provine din fișa Buget, costul personalului din suma costurilor zilnice din Prezențe. Pentru a le compara este util un articol de buget din categoria „Personal”.

### Categoriile de buget pot fi personalizate?

**Da.** Se pot adăuga valori în thesaurus 14.7 sau se poate scrie o categorie de mână. Folosirea acelorași termeni face lizibile totalurile și graficele.

### Calculele măsurătorilor se pierd la închiderea QGIS?

Măsurătorile salvate cu **Salvează** rămân în baza de date; rasterele și poligoanele rămân în dosarul `site_dashboard` al sitului. Un calcul nesalvat nu apare în istoric.

### Pot șterge o măsurătoare din istoric?

Nu din Panou. Măsurătorile sunt rânduri ale tabelului `computo_metrico_table` și pot fi șterse cu o interogare SQL.

---

*Documentatie PyArchInit - Gestiune Santier*
*Versiune: 5.31*
*Ultima actualizare: decembrie 2026*
