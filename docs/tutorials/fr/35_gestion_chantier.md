# PyArchInit - Gestion de Chantier

## Sommaire
1. [Introduction](#introduction)
2. [Accès au module](#accès-au-module)
3. [Tableau de bord du chantier](#tableau-de-bord-du-chantier)
4. [Personnel](#personnel)
5. [Présences](#présences)
6. [Équipements](#équipements)
7. [Budget](#budget)
8. [Métré et calcul DEM](#métré-et-calcul-dem)
9. [Visualisation 2D et 3D du métré](#visualisation-2d-et-3d-du-métré)
10. [Export PDF et CSV du tableau de bord](#export-pdf-et-csv-du-tableau-de-bord)
11. [Flux de travail conseillé](#flux-de-travail-conseillé)
12. [Résolution des problèmes](#résolution-des-problèmes)
13. [Foire aux questions](#foire-aux-questions)

---

## Introduction

Le module **Gestion de Chantier** regroupe les outils de la partie opérationnelle et administrative d'une fouille : personnel, présences journalières, équipements, budget et métré des volumes fouillés à partir de deux DEM. Les données sont stockées dans la base de données de PyArchInit (PostgreSQL ou SQLite) avec celles de la fouille, et chaque enregistrement appartient à un **site**.

<!-- VIDEO: Introduction au module Gestion de Chantier -->
> **Tutoriel vidéo** : [Insérer le lien de la vidéo d'introduction à la Gestion de Chantier]

### Composants du module

Le module se compose de cinq fenêtres :

| Fenêtre | Description | Table |
|---------|-------------|-------|
| **Tableau de bord** | Récapitulatif du budget, du personnel et des équipements, métré, export PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (lecture et historique) |
| **Personnel** | Données personnelles et contractuelles des personnes du chantier | `personale_table` |
| **Présences** | Registre journalier des présences, congés, maladies et heures travaillées | `presenze_table` |
| **Équipements** | Inventaire des équipements avec état, affectation et maintenances | `attrezzature_table` |
| **Budget** | Postes de dépense par année avec montants prévus et effectifs, plus un onglet d'analyse | `budget_table` |

### Vocabulaires (thésaurus)

Les listes déroulantes principales des fiches sont alimentées par le **Thésaurus** avec les codes **14.1–14.7**. Une nouvelle base de données n'a pas d'entrées : celles d'exemple, en 11 langues, se trouvent uniquement dans la base d'exemple `pyarchinit_db.sqlite`, et chaque projet les utilise, les modifie ou écrit les siennes. La fiche affiche celles de la langue de QGIS, puis celles qui n'existent que dans une autre langue. Les listes sont modifiables : on peut aussi saisir une valeur à la main.

| Code | Champ | Valeurs par défaut (français) |
|------|-------|-------------------------------|
| **14.1** | Personnel › Rôle | Directeur, Responsable de secteur, Archéologue, Technicien, Ouvrier, Restaurateur, Géomètre, Dessinateur, Photographe, Étudiant |
| **14.2** | Personnel › Type de Contrat | CDI, CDD, Collaboration, Indépendant, Bénévole, Stage |
| **14.3** | Présences › Type de Journée | Travail, Congé, Maladie, Autorisation, Repos, Déplacement |
| **14.4** | Équipements › Catégorie | Machine, Instrument topographique, Équipement photographique, Outil manuel, Équipement de sécurité, Équipement de laboratoire, Véhicule |
| **14.5** | Équipements › État | En utilisation, En maintenance, Hors service, Disponible |
| **14.6** | Équipements › Propriété | Propriété, Location, Prêt gratuit, Emprunt |
| **14.7** | Budget › Catégorie | Personnel, Matériaux, Équipements, Logistique, Documentation, Laboratoire, Autre |

---

## Accès au module

### Depuis la barre d'outils

Le module possède sa propre barre d'outils, **« pyArchInit - Gestione Cantiere »**, avec cinq icônes (réparties en trois groupes). Les icônes portent leur nom en français :

1. **Tableau de bord** -- ouvre le tableau de bord récapitulatif
2. **Personnel** -- ouvre la fiche du personnel
3. **Présences** -- ouvre la fiche des présences
4. **Équipement** -- ouvre la fiche des équipements
5. **Budget** -- ouvre la fiche du budget

<!-- IMAGE: Barre d'outils Gestion de Chantier avec les 5 icônes -->
> **Fig. 1** : Les cinq icônes de la barre « pyArchInit - Gestione Cantiere »

### Depuis le menu

Les mêmes cinq entrées se trouvent dans le menu **Extensions › pyArchInit - Archaeological GIS Tools**.

### Permissions

Avec une base de données **SQLite**, l'accès est toujours libre. Avec **PostgreSQL**, si la table des utilisateurs de pyArchInit (`pyarchinit_users`) existe, les cinq fenêtres ne s'ouvrent qu'aux utilisateurs actifs ayant le rôle **admin** ou **responsabile** et au superutilisateur `postgres` ; les autres voient apparaître le message **« Acces Refuse »**. Un utilisateur absent de la table, ou une base de données sans cette table, a un accès libre.

---

## Tableau de bord du chantier

Le **Tableau de bord** (titre de la fenêtre « pyArchInit - Tableau de Bord », contrôleur : `Cantiere.py`) est le tableau récapitulatif du module. Il ne se remplit pas : il lit les données des autres fiches.

### En-tête : Site, Année, Actualiser

En haut, toujours visibles, se trouvent :

| Contrôle | Fonctionnement |
|----------|----------------|
| **Site** | Liste des sites de la fiche Site. Si un site de travail est défini dans la configuration, il est sélectionné à l'ouverture |
| **Année** | L'année en cours et les neuf précédentes. Elle vaut **seulement pour le budget** : personnel, équipements et historique des métrés ne dépendent pas de l'année |
| **Actualiser** | Relit les données dans la base de données |

Quand on change de site ou d'année, le tableau de bord se met à jour tout seul.

### Les trois onglets

| Onglet | Contenu |
|--------|---------|
| **Vue d'ensemble** | En haut le **Résumé Budget** ; dessous, côte à côte, les récapitulatifs **Personnel** et **Équipement** |
| **Métré** | Choix des DEM et des polygones, **Calculer**, aire et volume, **Enregistrer**, le panneau **Analyse des coûts**, les boutons **Voir 2D**, **Voir 3D**, **Exporter 2DM + 3D** et la table de l'historique des métrés |
| **Exportation** | Les boutons **Exporter PDF** et **Exporter CSV** |

<!-- IMAGE: Onglets Vue d'ensemble / Métré / Exportation du tableau de bord -->
> **Fig. 2** : Le tableau de bord avec l'en-tête Site / Année / Actualiser et les trois onglets

### Résumé Budget

Il prend en compte les postes de budget du site et de l'année sélectionnés :

- **Prévu** : somme des montants prévus
- **Dépensé** : somme des montants effectifs
- **Barre de progression** : pourcentage du dépensé par rapport au prévu (elle s'arrête à 100 % ; à zéro s'il n'y a pas de prévu)
- **Diagramme circulaire « Budget par Catégorie »** : montants **effectifs** regroupés par catégorie (Plotly s'il est disponible, sinon matplotlib). Les postes sans catégorie sont regroupés sous « Other ». Si aucun poste n'a de montant effectif, le diagramme n'est pas dessiné

<!-- IMAGE: Résumé du budget avec barre de progression et diagramme circulaire -->
> **Fig. 3** : Résumé du budget avec barre de progression et diagramme par catégorie

### Récapitulatif Personnel

Il lit la fiche Présences du site :

| Indicateur | Mode de calcul |
|------------|----------------|
| **Présents** | Lignes avec un type de journée travaillée : « Travail » ou « Déplacement » (et leurs équivalents dans les autres langues, ainsi que les valeurs des versions précédentes comme « Ordinaria », « Mezza giornata », « Formazione ») |
| **Congé** | Lignes avec le type de journée « Congé » |
| **Maladie** | Lignes avec le type de journée « Maladie » |
| **Heures Totales** | Somme des heures normales et supplémentaires du mois en cours |
| **Coût Total** | Somme des coûts journaliers du mois en cours |

La comparaison ne distingue pas majuscules et minuscules. « Autorisation » et « Repos » n'entrent dans aucun compteur. Attention à deux solutions de repli :

- **Présents / Congé / Maladie** comptent les présences **d'aujourd'hui** ; s'il n'y a aucun enregistrement aujourd'hui, ils comptent **tous** les enregistrements du site.
- **Heures Totales / Coût Total** additionnent le **mois en cours** ; s'il n'y a rien dans le mois, ils additionnent **tous** les enregistrements du site.

<!-- IMAGE: Récapitulatif du personnel du tableau de bord -->
> **Fig. 4** : Récapitulatif du personnel dans le tableau de bord

### Récapitulatif Équipement

| Indicateur | Mode de calcul |
|------------|----------------|
| **Total** | Tous les équipements du site |
| **En Usage** | État « En utilisation » (et les équivalents dans les autres langues) |
| **En Maintenance** | État « En maintenance » |
| **Alerte de maintenance** | En rouge **« ⚠ N maintenance en retard! »** s'il existe des équipements dont la **Prochaine Maintenance** est antérieure à aujourd'hui ; sinon en vert **« Aucun retard »** |

Les équipements **réformés** (« Hors service », « Dismessa », « Fuori uso ») ne déclenchent pas l'alerte. Les états « Hors service » et « Disponible » n'ont pas de compteur propre : ils n'entrent que dans **Total**.

<!-- IMAGE: Récapitulatif des équipements avec alerte de maintenance en retard -->
> **Fig. 5** : Récapitulatif des équipements avec l'alerte des maintenances en retard

### Historique des métrés

En bas de l'onglet **Métré**, une table liste les métrés **enregistrés** pour le site, avec les colonnes **Date**, **Type**, **Surface (m²)**, **Volume (m³)** et **Notes**. Le calcul et l'enregistrement sont décrits dans la section [Métré et calcul DEM](#métré-et-calcul-dem).

---

## Personnel

La fiche **Personnel** (contrôleur : `Personale.py`) est le registre des personnes du chantier. Elle possède la barre d'outils DBMS standard de PyArchInit (navigation, nouvel enregistrement, enregistrer, supprimer, rechercher, trier, tout afficher).

### Champs de la fiche

| Section | Champ | Description |
|---------|-------|-------------|
| En-tête | **Site** | Site du chantier. **Obligatoire** |
| Données Personnelles | **Prénom**, **Nom** | **Obligatoires** |
| Données Personnelles | **Rôle** | Liste du thésaurus 14.1 |
| Données Personnelles | **Qualification** | Titre professionnel, texte libre |
| Données Personnelles | **Numéro Fiscal** | Avec le site, il forme la clé unique : il ne peut pas y avoir deux personnes avec le même numéro fiscal sur le même site |
| Données Personnelles | **Courriel**, **Téléphone**, **Adresse** | Coordonnées |
| Données Personnelles | **Date de Naissance** | Calendrier |
| Contrat | **Type de Contrat** | Liste du thésaurus 14.2 |
| Contrat | **Date de Début**, **Date de Fin** | Période du contrat |
| Contrat | **Tarif Horaire** | Euros par heure ; la fiche Présences s'en sert pour calculer le coût de la journée |
| Contrat | **Tarif Journalier** | Euros par jour ; la fiche Présences l'utilise (÷ 8 heures) s'il n'y a pas de tarif horaire ; il apparaît dans la liste du personnel des exports du tableau de bord |
| Contrat | **IBAN** | Donnée administrative |
| Statut | **Actif** | Case à cocher : cochée = en service. C'est seulement une information, elle ne filtre pas les autres fiches |
| En bas | **Notes** | Texte libre |

Les dates que l'on ne règle pas restent au **01/01/2000** et sont enregistrées ainsi. Les montants s'écrivent avec le point décimal ; une valeur non numérique est ignorée.

<!-- IMAGE: Fiche Personnel avec les champs remplis -->
> **Fig. 6** : La fiche Personnel

---

## Présences

La fiche **Présences** (contrôleur : `Presenze.py`) est le registre journalier. Chaque ligne est unique par **site, personne, date et équipe** : deux équipes différentes de la même personne le même jour sont admises.

### Champs de la fiche

| Champ | Description |
|-------|-------------|
| **Site** | **Obligatoire** |
| **Personnel** | Liste des personnes du site sous la forme « id - Prénom Nom » ; dans la base de données on enregistre le numéro `id_personale` |
| **Date** | **Obligatoire** : avec la date par défaut 01/01/2000, l'enregistrement est bloqué |
| **Heure Arrivée**, **Heure Départ** | Format hh:mm ; quand les deux sont remplies, la fiche calcule les heures |
| **Heures Normales**, **Heures Supplémentaires** | Calculées à partir des horaires : jusqu'à 8 heures normales, le reste en heures supplémentaires. Les heures supplémentaires peuvent être corrigées à la main (point décimal) |
| **Type de Journée** | Liste du thésaurus 14.3 |
| **Équipe** | Texte libre (par ex. « Matin », « Après-midi ») |
| **Zone de Travail** | Texte libre |
| **Coût Journalier** | Euros, calculé à partir du tarif de la personne (voir ci-dessous) |
| **Notes** | Texte libre |

Comment la fiche calcule les heures et le coût :

- Les **heures** sont recalculées quand on **modifie** l'Heure Arrivée ou l'Heure Départ et qu'on quitte le champ (Entrée ou Tab). Un départ antérieur à l'arrivée compte comme une équipe à cheval sur minuit. La fiche n'a pas de champ pause : tout l'intervalle est compté, la pause se retire donc en corrigeant l'horaire
- Le **coût** vaut (heures normales + heures supplémentaires × 1,25) × **Tarif Horaire** de la personne (fiche Personnel) ; si la personne n'a qu'un **Tarif Journalier**, le tarif horaire est le tarif journalier ÷ 8. Il est recalculé quand les horaires changent, quand on corrige les heures supplémentaires et quand on choisit la personne
- Si la personne n'a aucun tarif, le coût reste tel quel
- Parcourir les enregistrements ne recalcule **rien** : les heures et le coût enregistrés, y compris avec des versions précédentes, restent tant qu'on ne change pas un horaire, les heures supplémentaires ou la personne

### Boutons rapides

| Bouton | Effet |
|--------|-------|
| **Enregistrer Aujourd'hui** | Date du jour, **Type de Journée = « Travail »**, heure d'arrivée = heure actuelle, 8 heures normales, 0 heure supplémentaire, **Équipe = « Matin »** ; si la personne est déjà choisie, le coût d'après son tarif |
| **Congé** / **Maladie** / **Permission** | Date du jour, le type de journée correspondant (« Congé », « Maladie », « Autorisation »), horaires vidés, heures et coût à 0 |

Le type de journée est pris dans le thésaurus de la langue utilisée (« Travail » en français, « Working » en anglais, « Arbeitstag » en allemand…) ; si le thésaurus est vide, on utilise la même valeur par défaut. Si l'on consultait un enregistrement, le bouton passe d'abord à un **nouvel enregistrement** puis le remplit, donc l'enregistrement consulté n'est pas modifié ; les quatre boutons se comportent de la même façon à partir d'un enregistrement nouveau ou consulté. L'enregistrement doit ensuite être sauvegardé avec **Enregistrer**.

### Export

- **Exporter PDF** : rapport A4 paysage des enregistrements courants (ceux affichés après une recherche, ou tous), avec le prénom et le nom à la place du numéro de la personne
- **Exporter Excel** : fichier **CSV** ou **Excel (.xlsx)** des enregistrements courants ; la personne y figure par son numéro `id_personale`

<!-- IMAGE: Fiche Présences avec les boutons rapides -->
> **Fig. 7** : La fiche Présences avec les boutons Enregistrer Aujourd'hui, Congé, Maladie, Permission

---

## Équipements

La fiche **Équipement** (contrôleur : `Attrezzature.py`) est l'inventaire du chantier. Chaque équipement est unique par **site et code d'inventaire**.

### Champs de la fiche

| Section | Champ | Description |
|---------|-------|-------------|
| En-tête | **Site** | **Obligatoire** |
| Identification | **Code Inventaire** | Avec le site, il forme la clé unique |
| Identification | **Nom** | **Obligatoire**, saisi à la main |
| Identification | **Catégorie** | Liste du thésaurus 14.4 |
| Identification | **Marque**, **Modèle**, **Numéro de Série** | Texte libre |
| Propriété et Coûts | **Propriété** | Liste du thésaurus 14.6 |
| Propriété et Coûts | **Date d'Achat**, **Coût d'Achat**, **Coût Location/Jour** | Dates et montants en euros |
| État et Affectation | **État** | Liste du thésaurus 14.5 |
| État et Affectation | **Assigné à** | Numéro d'identification de la personne (id de la fiche Personnel) ; n'accepte que des chiffres, vide si non affecté |
| Maintenance | **Dernière Maintenance**, **Prochaine Maintenance** | Calendrier |
| En bas | **Notes** | Texte libre |

### Valeurs de l'état

| Valeur | Effet dans le tableau de bord |
|--------|-------------------------------|
| **En utilisation** | Compté dans « En Usage » |
| **En maintenance** | Compté dans « En Maintenance » |
| **Hors service** | Considéré comme réformé : aucune alerte de maintenance |
| **Disponible** | Seulement dans le total |

### Alerte de maintenance

À l'ouverture d'un enregistrement, si la **Prochaine Maintenance** est **aujourd'hui ou déjà passée**, la fiche affiche l'alerte « L'équipement '…' nécessite une maintenance ! », sauf pour les équipements hors service. Le tableau de bord compte en revanche les dates **antérieures à aujourd'hui**.

Attention : une **Prochaine Maintenance** jamais réglée reste au 01/01/2000 et apparaît donc comme dépassée. Après chaque intervention, mettre à jour à la fois la dernière et la prochaine maintenance.

<!-- IMAGE: Fiche Équipement avec les champs remplis -->
> **Fig. 8** : La fiche Équipement

---

## Budget

La fiche **Budget** (contrôleur : `Budget.py`) a deux onglets : **Données** et **Analytique**.

### Onglet Données

| Section | Champ | Description |
|---------|-------|-------------|
| En-tête | **Site** | **Obligatoire** |
| En-tête | **Année** | **Obligatoire** et numérique |
| Poste de Dépense | **Catégorie** | Liste du thésaurus 14.7 ; les totaux et les graphiques regroupent selon cette valeur |
| Poste de Dépense | **Description** | Texte libre |
| Poste de Dépense | **Fournisseur**, **Numéro de Facture** | Texte libre |
| Poste de Dépense | **Date de Dépense** | Utilisée par le graphique mensuel de l'Analytique |
| Poste de Dépense | **Date d'Enregistrement** | Référence administrative |
| Montants | **Montant Prévu**, **Montant Effectif** | Euros, avec le point décimal |
| En bas | **Notes** | Texte libre |

Plusieurs postes peuvent avoir la même catégorie.

### Onglet Analytique

Il se met à jour quand on l'ouvre ou avec **Actualiser Analytique** ; le filtre **Année** (vide = toutes les années) restreint les postes du site.

- Quatre cadres : **Total Prévu**, **Total Effectif**, **Écart** (prévu − effectif : vert s'il est positif, rouge s'il est négatif) et **Utilisation du Budget** (barre verte jusqu'à 100 %, rouge au-delà)
- Tableau par catégorie : prévu, effectif, écart, pourcentage et état **Sous Budget** / **Dans le Budget** / **Hors Budget**, avec une ligne des totaux
- Graphiques **Dépenses par Catégorie**, **Tendance Mensuelle des Dépenses** (par mois de la Date de Dépense) et **Écart par Catégorie**
- **Exporter PDF Analytique** : PDF du récapitulatif

### Exemple de structure du budget

| Catégorie | Description | Montant prévu | Montant effectif |
|-----------|-------------|:-------------:|:----------------:|
| Personnel | Rémunérations des archéologues | 15000.00 | 12350.00 |
| Personnel | Rémunérations des ouvriers | 8000.00 | 7200.00 |
| Équipements | Location de la station totale | 3000.00 | 3000.00 |
| Matériaux | Bâches de couverture | 500.00 | 480.00 |
| Logistique | Carburant | 2000.00 | 1800.00 |
| Documentation | Sachets, étiquettes, fiches | 300.00 | 250.00 |

<!-- IMAGE: Onglet Analytique de la fiche Budget -->
> **Fig. 9** : L'onglet Analytique de la fiche Budget

---

## Métré et calcul DEM

Le métré se fait dans l'onglet **Métré** du tableau de bord et compare **deux DEM** de la même fouille : un **avant** et un **après**.

### Les contrôles

| Contrôle | Usage |
|----------|-------|
| **MNT avant** | Raster du terrain avant la fouille |
| **MNT après** | Raster du terrain après la fouille |
| **Couche de polygones** | Facultatif : polygone de la zone d'intervention, utilisé comme **masque de découpage** |
| **Murs / Structures** | Facultatif : polygones des murs et structures à **exclure** du volume |
| **Calculer** | Lance le calcul |
| **Surface (m²)**, **Volume (m³)** | Résultats |
| **Enregistrer** | Enregistre le résultat dans l'historique |

Les listes déroulantes énumèrent les couches raster et polygonales du projet QGIS et se **rechargent à chaque clic sur Calculer** : une couche ajoutée après l'ouverture du tableau de bord est trouvée tout de suite.

### Procédure

1. Charger dans QGIS les deux DEM (même système de référence)
2. Ouvrir le **Tableau de bord**, onglet **Métré**
3. Choisir **MNT avant** et **MNT après** : ce doivent être deux rasters **différents** (y compris comme fichiers sur le disque), sinon le calcul s'arrête avec un avertissement
4. Facultatif : choisir la **Couche de polygones** et/ou **Murs / Structures**
5. Cliquer sur **Calculer**
6. Lire l'aire et le volume ; cliquer sur **Enregistrer** pour les conserver dans l'historique

### Ce qui est calculé

- La différence est **DEM pre − DEM post** sur la grille du DEM pre : valeurs **positives** = terrain enlevé (déblai), **négatives** = terrain ajouté (remblai)
- **Volume (m³)** : somme des valeurs absolues de la différence multipliées par l'aire du pixel, c'est-à-dire le mouvement de terre total (déblai + remblai)
- **Surface (m²)** : surface des cellules où la différence dépasse **1 cm**

### Polygone de découpage

Lorsqu'une **Couche de polygones** est choisie, les deux DEM sont découpés sur le polygone **avant** la différence, sur la même grille de pixels que le DEM pre (ainsi les deux découpages restent alignés). Les DEM découpés sont ajoutés au projet. Le résultat du découpage (fichiers écrits, ou la raison de l'échec : SCR différent, aucune intersection, fichier illisible) apparaît dans la **barre de messages de QGIS**.

### Murs et structures

Avec une couche dans **Murs / Structures**, les cellules couvertes par les polygones des murs deviennent NODATA dans le raster de différence et n'entrent pas dans le volume. La barre de messages le confirme (par ex. `walls masked: muri_trincea_42`).

### Enregistrement dans l'historique

Le calcul **ne** s'enregistre **pas** tout seul : c'est le rôle de **Enregistrer**, qui consigne le site, le nom « Calcolo aaaa-mm-jj hh:mm », le type `differenza_dem`, les noms des DEM et du polygone, l'aire, le volume et la date. L'historique se met à jour immédiatement. Les métrés de type `dem_poligono` enregistrés avec des versions précédentes restent visibles dans l'historique, mais ce mode ne peut plus être choisi : le polygone ne sert plus qu'au découpage.

### Analyse des coûts

Le panneau **Analyse des coûts**, sous **Enregistrer**, comporte deux valeurs à régler :

- **Coût unitaire** (€/m³)
- **Productivité** (m³ par jour ; le champ affiche « m³/day »)

et trois résultats calculés sur le volume courant : **Coût total** (volume × coût unitaire), **Jours estimés** (volume ÷ productivité) et **Coût journalier** (coût unitaire × productivité). Les deux valeurs sont mémorisées **par site** dans les paramètres de QGIS (`pyArchInit/site_dashboard/costs/<site>/…`) et rechargées quand on revient sur ce site.

### Applications pratiques

- **Volumes de fouille** : en comparant les DEM de deux campagnes, on obtient le volume déplacé
- **Secteurs** : avec le polygone de découpage, le calcul se limite à une tranchée ou à une zone
- **Structures** : avec les murs exclus, le volume ne concerne que la terre
- **Documentation progressive** : l'historique enregistre l'avancement dans le temps

<!-- IMAGE: Onglet Métré après un calcul -->
> **Fig. 10** : L'onglet Métré après un calcul, avec l'aire, le volume et l'Analyse des coûts

---

## Visualisation 2D et 3D du métré

### Ce qui se passe quand on clique sur « Calculer »

1. Le raster de différence est enregistré en GeoTIFF dans `<PYARCHINIT_HOME>/site_dashboard/<nom du site>/`, où se trouvent aussi les découpages, le polygone de la zone et les fichiers 2DM
2. Il est ajouté au projet dans le groupe **« Tableau de Bord - Métré »**
3. Il reçoit une rampe de couleurs divergente centrée sur zéro : **rouge** pour le déblai (valeurs positives), **bleu** pour le remblai (valeurs négatives), presque blanc autour de zéro
4. Les cellules dont la variation dépasse 1 cm deviennent une couche polygonale **« Cut area »** (GeoPackage, nommée « Cut area - <site> »), avec un remplissage rouge semi-transparent, dans le même groupe
5. La carte se cadre sur l'emprise du calcul
6. Les boutons **Voir 2D**, **Voir 3D** et **Exporter 2DM + 3D** s'activent

### Voir 2D

Ouvre la fenêtre **« Coupes MNT - Métré »** (matplotlib) :

| Panneau | Description |
|---------|-------------|
| **Différence MNT (avant - après)** | Carte de chaleur de la différence |
| **Distribution déblai / remblai** | Histogramme des profondeurs de déblai et des hauteurs de remblai |
| **Coupe longitudinale (E-O)** | DEM pre et DEM post le long d'une ligne, avec le volume fouillé rempli entre les deux courbes |
| **Coupe transversale (N-S)** | La même chose le long d'une colonne |
| **Ligne (0 = nord)** / **Colonne (0 = ouest)** | Déplacent les deux sections sur le raster |
| **Enregistrer PNG** | Enregistre la figure entière comme image |

Si la fenêtre ne peut pas s'ouvrir, le bouton se contente de cadrer la carte sur le raster de différence.

<!-- IMAGE: Fenêtre Coupes MNT avec carte de chaleur, histogramme et sections -->
> **Fig. 11** : La fenêtre de Voir 2D avec la carte de chaleur, l'histogramme et les deux sections

### Voir 3D

Ouvre la **« Vue 3D MNT - Métré »** en choisissant le premier moteur disponible, dans l'ordre :

1. **PyVista** (VTK)
2. **Plotly** dans une vue web (Qt WebEngine est nécessaire)
3. **Vue 3D de QGIS** (`Qgs3DMapCanvas`), avec le DEM pre comme terrain et la différence drapée dessus
4. **matplotlib**, qui fonctionne toujours (des pics peuvent apparaître sur les bords du découpage)

Le moteur utilisé, ou la raison pour laquelle un moteur a été ignoré, apparaît dans la barre de messages de QGIS. Dans les fenêtres PyVista, Plotly et matplotlib on trouve :

| Contrôle | Description |
|----------|-------------|
| **Mode** | **Avant + Après**, **Différence seule**, **MNT avant seul** |
| **Exagération Z** | De 0,1 à 20 (2 par défaut) |
| **Enregistrer PNG** / **Fermer** | Enregistre l'image / ferme |

<!-- IMAGE: Vue 3D en mode Avant + Après -->
> **Fig. 12** : La vue 3D du métré en mode Avant + Après

### Exporter 2DM + 3D

Écrit sur le disque, dans le dossier du site, un fichier **2DM** pour le DEM pre et un pour le DEM post (maillage régulier de quadrilatères ; au-delà d'environ **15 000 cellules** le DEM est rééchantillonné, les cellules NODATA sont ignorées et le maillage suit le découpage). Ouvre ensuite la vue 3D (PyVista, sinon Plotly, sinon matplotlib). Les fichiers 2DM **ne** sont **pas** chargés dans le projet QGIS : ils servent à des programmes externes.

---

## Export PDF et CSV du tableau de bord

Les boutons se trouvent dans l'onglet **Exportation**. Un site doit être sélectionné. Le fichier proposé est `site_dashboard_<site>_<année>` dans le dossier de PyArchInit.

### Export PDF

Rapport A4 avec :

- **Page de couverture** avec le site, l'année et la date de génération
- **Résumé du Budget** du site et de l'année : tableau Catégorie / Description / Prévu / Réel / Écart avec total et diagramme en barres par catégorie
- **Personnel** : liste des personnes du site (Prénom, Nom, Rôle, Contrat, Email, Tarif Journalier)
- **Inventaire des Équipements** : Code, Nom, Catégorie, Marque, Modèle, État
- **Métré** : tous les métrés enregistrés du site, avec l'aire et le volume totaux
- **Analyse des coûts** : coût unitaire et productivité réglés, et pour chaque métré le volume, le coût, les jours et le coût journalier, avec les totaux
- **Statistiques** : total du personnel, total des équipements, prévu, réel, écart, nombre de métrés, aire et volume totaux, déblai et remblai, coût total et jours

Dans les statistiques, **Déblai** additionne les volumes des métrés `differenza_dem` et **Remblai** ceux des autres types (les anciens `dem_poligono`). Le PDF utilise des caractères Unicode, il rend donc correctement les lettres accentuées, le grec, l'arabe, le roumain et le polonais.

### Export CSV

- Encodage **UTF-8 avec BOM** et séparateur **`;`**, pour qu'Excel l'ouvre correctement
- Sections : `=== MÉTADONNÉES ===`, `=== BUDGET ===`, `=== PERSONNEL ===`, `=== ÉQUIPEMENT ===`, `=== MÉTRÉ ===`, `=== ANALYSE DES COÛTS ===`, `=== RÉSUMÉ ===`
- Le budget comprend le fournisseur, la facture et la date ; le personnel aussi le téléphone ; les équipements aussi la propriété
- Les en-têtes sont dans la langue de QGIS (les 11 langues)

<!-- IMAGE: PDF exporté depuis le tableau de bord -->
> **Fig. 13** : Exemple de PDF exporté depuis le tableau de bord

---

## Flux de travail conseillé

### Phase initiale (avant la fouille)

1. **Configurer le site** dans la fiche Site de PyArchInit (s'il n'existe pas déjà)
2. **Saisir le personnel** avec rôle, contrat et tarifs
3. **Saisir les équipements** avec leur état et leurs dates de maintenance
4. **Définir le budget** : les postes prévus pour la campagne, avec l'année et le montant prévu

### Phase opérationnelle (pendant la fouille)

1. **Enregistrer les présences chaque jour** (Enregistrer Aujourd'hui, puis Enregistrer)
2. **Mettre à jour les montants effectifs** du budget au fur et à mesure des dépenses
3. **Mettre à jour l'état des équipements** et les maintenances effectuées
4. **Consulter le tableau de bord** pour suivre l'avancement

### Phase de clôture (fin de la fouille)

1. **Calculer les volumes** avec le métré et les enregistrer avec **Enregistrer**
2. **Vérifier le budget final** dans l'onglet Analytique
3. **Clôturer les contrats** : Date de Fin et case Actif dans la fiche Personnel
4. **Exporter** le PDF ou le CSV du tableau de bord

```
Début de campagne       Pendant la fouille         Fin de campagne
 +-----------+          +----------------+         +-----------+
 | Personnel |   --->   | Présences      |   --->  | Métré     |
 | Équipem.  |          | (quotidiennes) |         |           |
 | Budget    |          | Budget         |         | Budget    |
 | (prévu)   |          | (effectif)     |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Tableau de bord
                        (suivi continu)
```

---

## Résolution des problèmes

### Le tableau de bord n'affiche pas de données

- Vérifier le **site** sélectionné et cliquer sur **Actualiser**
- Pour le budget, vérifier aussi l'**année** : le résumé ne prend en compte que les postes de cette année
- Sous PostgreSQL, si « Acces Refuse » apparaît, le rôle admin ou responsabile est nécessaire

### « Présents » reste à zéro

- Le type de journée doit être « Travail » ou « Déplacement » (ou un équivalent dans les autres langues) ; une valeur différente saisie à la main n'est pas comptée
- « Autorisation » et « Repos » ne sont pas comptés comme présences

### Le diagramme circulaire du budget est vide

- Le diagramme utilise les **montants effectifs** : il faut au moins un poste du site et de l'année avec un montant effectif supérieur à zéro

### Alertes de maintenance inattendues

- Une **Prochaine Maintenance** jamais réglée reste au 01/01/2000 et apparaît comme dépassée : saisir la vraie date
- Pour un équipement qui n'est plus utilisé, régler l'état sur **Hors service**

### Le calcul DEM s'arrête

- « Select both DEM layers » : choisir les deux DEM
- DEM pre et DEM post sont la même couche ou le même fichier : choisir deux rasters différents
- Le découpage n'est pas appliqué : lire la raison dans la barre de messages de QGIS (SCR différent de celui des DEM, polygone qui ne touche pas les rasters)

### La personne n'apparaît pas dans la liste Personnel des Présences

- La liste n'affiche que les personnes du **site** sélectionné dans la fiche Présences

---

## Foire aux questions

### Le module fonctionne-t-il aussi bien avec PostgreSQL qu'avec SQLite ?

**Oui.** Les tables et les valeurs du thésaurus sont créées par la mise à jour de la base de données sur les deux. Sous PostgreSQL, l'accès peut être limité par rôle (voir [Accès au module](#accès-au-module)).

### Puis-je gérer plusieurs chantiers ?

**Oui.** Chaque enregistrement appartient à un site ; le tableau de bord affiche le site sélectionné.

### Le budget est-il lié aux coûts du personnel ?

Non. Le budget vient de la fiche Budget, le coût du personnel de la somme des coûts journaliers des Présences. Pour les comparer, il est utile de créer un poste de budget de la catégorie « Personnel ».

### Les catégories de budget peuvent-elles être personnalisées ?

**Oui.** On peut ajouter des valeurs au thésaurus 14.7 ou saisir une catégorie à la main. Utiliser toujours les mêmes termes rend les totaux et les graphiques lisibles.

### Les calculs du métré sont-ils perdus à la fermeture de QGIS ?

Les métrés enregistrés avec **Enregistrer** restent dans la base de données ; les rasters et les polygones restent dans le dossier `site_dashboard` du site. Un calcul non enregistré n'apparaît pas dans l'historique.

### Puis-je supprimer un métré de l'historique ?

Pas depuis le tableau de bord. Les métrés sont des lignes de la table `computo_metrico_table` et peuvent être supprimés avec une requête SQL.

---

*Documentation PyArchInit - Gestion de Chantier*
*Version : 5.31*
*Dernière mise à jour : Décembre 2026*
