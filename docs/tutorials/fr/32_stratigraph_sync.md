# PyArchInit - StratiGraph : Panneau de Synchronisation

> Le panneau et la fenetre de la salle suivent la langue de l'interface de QGIS ; les boutons sont cites ici tels qu'ils apparaissent en francais.

## Sommaire
1. [Introduction](#introduction)
2. [Acces au panneau](#acces-au-panneau)
3. [Comprendre l'interface](#comprendre-linterface)
4. [Exportation des bundles](#exportation-des-bundles)
5. [Synchronisation](#synchronisation)
6. [Gestion de la file d'attente](#gestion-de-la-file-dattente)
7. [Envoyer un site dans une salle StratiGraph](#envoyer-un-site-dans-une-salle-stratigraph)
8. [Configuration](#configuration)
9. [Depannage](#depannage)
10. [Questions Frequentes](#questions-frequentes)

---

## Introduction

A partir de la version **5.0.2-alpha**, PyArchInit inclut un panneau **StratiGraph Sync** qui permet la synchronisation offline-first des donnees avec le Knowledge Graph de StratiGraph. Ce panneau fait partie du projet europeen **StratiGraph** (Horizon Europe) et implemente le flux de travail offline-first : vous travaillez localement sans internet, exportez des bundles quand vous etes pret, et le systeme se synchronise automatiquement lorsque la connectivite est retablie.

<!-- VIDEO : Introduction a StratiGraph Sync -->
> **Video Tutorial** : [Inserer le lien video introduction StratiGraph Sync]

### Apercu du flux de travail

```
1. Travail hors ligne   2. Exporter Bundle     3. Synchronisation
   (OFFLINE_EDITING)       (LOCAL_EXPORT)        (QUEUED_FOR_SYNC)
        |                      |                      |
   Saisie de donnees     Exporter + Valider     Upload quand en ligne
   normale dans          + Mettre en file       avec retry
   PyArchInit            d'attente              automatique
```

---

## Acces au panneau

Le panneau StratiGraph Sync est masque par defaut et peut etre active via un bouton dans la barre d'outils.

### Depuis la barre d'outils

1. Rechercher le bouton **StratiGraph Sync** dans la barre d'outils PyArchInit -- il a une icone verte avec des fleches de synchronisation et la lettre "S"
2. Cliquer sur le bouton pour **afficher** le panneau (c'est un bouton a bascule)
3. Cliquer a nouveau pour **masquer** le panneau

Le panneau apparait comme un **dock widget a gauche** dans l'interface QGIS. Vous pouvez le faire glisser et le repositionner comme tout autre panneau QGIS.

<!-- IMAGE : Bouton de la barre d'outils pour StratiGraph Sync -->
> **Fig. 1** : Le bouton StratiGraph Sync dans la barre d'outils (icone verte avec fleches de synchronisation et "S")

<!-- IMAGE : Panneau ancre sur le cote gauche de QGIS -->
> **Fig. 2** : Le panneau StratiGraph Sync ancre sur le cote gauche de la fenetre QGIS

---

## Comprendre l'interface

> **Depuis la version 5.18.1, le panneau n'affiche que «Envoyer le site vers une salle…» et le journal.** État, connexion, file, «Exporter le paquet», «Synchroniser maintenant» et «File…» sont masqués : ils appartiennent à la synchronisation par paquets (bundle) de la Phase 2, alors que le nœud StratiGraph échange des **salles et des opérations**, pas des paquets. Les sections suivantes, jusqu'à «Envoyer un site dans une salle StratiGraph», décrivent ce mécanisme : il reviendra, ou sera retiré, quand la synchronisation entre nœuds sera décidée.

Le panneau StratiGraph Sync est divise en plusieurs sections, de haut en bas.

### Indicateur d'etat

L'**indicateur d'etat** en haut du panneau affiche l'etat actuel de synchronisation de vos donnees. Les etats possibles sont :

| Etat | Icone | Description |
|------|-------|-------------|
| **OFFLINE_EDITING** | Crayon | Vous travaillez localement, editant les donnees normalement |
| **LOCAL_EXPORT** | Paquet | Un bundle est en cours d'exportation depuis les donnees locales |
| **LOCAL_VALIDATION** | Coche | Le bundle exporte est en cours de validation |
| **QUEUED_FOR_SYNC** | Horloge | Le bundle a ete valide et attend d'etre televerse |
| **SYNC_SUCCESS** | Cercle vert | La derniere synchronisation s'est terminee avec succes |
| **SYNC_FAILED** | Cercle rouge | La derniere tentative de synchronisation a echoue |

### Indicateur de connexion

Sous l'indicateur d'etat, l'**indicateur de connexion** montre si le systeme peut atteindre le serveur StratiGraph :

| Statut | Signification |
|--------|---------------|
| **Online** | Le point de terminaison de health check est accessible ; la synchronisation automatique est active |
| **Offline** | Le point de terminaison de health check n'est pas accessible ; les bundles seront mis en file d'attente |

Le systeme verifie automatiquement la connectivite toutes les **30 secondes** (configurable).

### Compteur de file d'attente

Le **compteur de file d'attente** affiche deux nombres :

- **Bundles en attente** : Nombre de bundles attendant d'etre televerses
- **Bundles en echec** : Nombre de bundles dont le telechargement a echoue (seront automatiquement retentes)

### Derniere synchronisation

Affiche l'**horodatage** et le **resultat** (succes ou echec) de la derniere tentative de synchronisation.

### Boutons d'action

| Bouton | Action |
|--------|--------|
| **Exporter le paquet** | Cree un bundle depuis vos donnees locales, le valide et l'ajoute a la file de synchronisation |
| **Synchroniser maintenant** | Force une tentative immediate de synchronisation (disponible uniquement en ligne) |
| **File...** | Ouvre la boite de dialogue de gestion de file d'attente affichant toutes les entrees |
| **Envoyer le site vers une salle...** | Se connecte a un noeud StratiGraph et apporte un site dans une salle (voir ci-dessous) |

### Journal d'activite

En bas du panneau, un **journal d'activite** deroulant affiche des entrees horodatees de l'activite recente, y compris les changements d'etat, les exportations, les validations et les tentatives de synchronisation.

<!-- IMAGE : Panneau complet avec toutes les sections annotees -->
> **Fig. 3** : Le panneau StratiGraph Sync complet avec toutes les sections etiquetees

---

## Exportation des bundles

L'exportation d'un bundle empaquete vos donnees archeologiques locales dans un format structure pret a etre televerse vers le Knowledge Graph de StratiGraph.

### Procedure etape par etape

1. S'assurer d'avoir sauvegarde tout le travail en cours dans PyArchInit
2. Ouvrir le panneau StratiGraph Sync (s'il n'est pas deja visible)
3. Cliquer sur le bouton **Exporter le paquet**
4. Le systeme effectue automatiquement trois operations :
   - **Exportation** : Les donnees locales sont empaquetees dans un fichier bundle
   - **Validation** : Le bundle est verifie pour la completude et l'integrite des donnees
   - **Mise en file d'attente** : Le bundle valide est ajoute a la file de synchronisation
5. Observer l'**indicateur d'etat** qui passe par : `LOCAL_EXPORT` -> `LOCAL_VALIDATION` -> `QUEUED_FOR_SYNC`
6. Le **journal d'activite** enregistre chaque etape avec un horodatage

### Que contient un bundle

Un bundle contient toutes les entites archeologiques qui ont des UUID (voir le Tutorial 31 pour les details sur les UUID). Chaque entite est identifiee par son `entity_uuid`, garantissant que le meme enregistrement est toujours reconnu sur le serveur.

<!-- IMAGE : Bouton Exporter le paquet et transition d'etat -->
> **Fig. 4** : Clic sur "Exporter le paquet" et observation des changements d'etat dans le panneau

---

## Synchronisation

### Synchronisation automatique

Lorsque le systeme detecte que vous etes **en ligne** (le health check reussit), il televerse automatiquement tous les bundles en attente de la file d'attente. Aucune intervention manuelle n'est requise.

Le processus de synchronisation automatique :

1. La verification de connectivite reussit (le point de terminaison de health check repond)
2. L'indicateur de connexion passe a **Online**
3. Les bundles en attente dans la file sont televerses un par un
4. Les bundles televerses avec succes sont marques comme `SYNC_SUCCESS`
5. L'horodatage et le resultat de la **derniere synchronisation** sont mis a jour

### Synchronisation manuelle

Si vous souhaitez forcer une tentative immediate de synchronisation :

1. S'assurer que l'indicateur de connexion affiche **Online**
2. Cliquer sur le bouton **Synchroniser maintenant**
3. Le systeme tente immediatement de televerser tous les bundles en attente

Le bouton **Synchroniser maintenant** n'est efficace que lorsque le systeme est en ligne.

### Retry automatique avec backoff exponentiel

Si un telechargement echoue, le systeme **n'abandonne pas**. Au lieu de cela, il retente automatiquement avec des delais croissants :

| Tentative | Delai |
|-----------|-------|
| 1er retry | 30 secondes |
| 2e retry | 60 secondes |
| 3e retry | 120 secondes |
| 4e retry | 5 minutes |
| 5e retry | 15 minutes |

Cela empeche de surcharger le serveur lorsqu'il est temporairement indisponible tout en assurant la livraison finale.

<!-- IMAGE : Bouton Synchroniser maintenant et indicateur de connexion -->
> **Fig. 5** : Le bouton "Synchroniser maintenant" et l'indicateur d'etat de connexion

---

## Gestion de la file d'attente

Le bouton **File...** ouvre une boite de dialogue detaillee ou vous pouvez inspecter tous les bundles dans la file de synchronisation.

### Colonnes de la boite de dialogue de file d'attente

| Colonne | Description |
|---------|-------------|
| **ID** | Identifiant unique de l'entree dans la file d'attente |
| **Status** | Etat actuel de l'entree (pending, syncing, success, failed) |
| **Attempts** | Nombre de tentatives de telechargement effectuees jusqu'a present |
| **Created** | Horodatage de l'ajout du bundle a la file d'attente |
| **Last Error** | Message d'erreur de la derniere tentative echouee (vide si aucune erreur) |
| **Bundle path** | Chemin du fichier bundle dans le systeme de fichiers |

### Interpreter les entrees de la file d'attente

- Les entrees **Pending** sont en attente de telechargement
- Les entrees **Success** ont ete televersees et confirmees par le serveur
- Les entrees **Failed** seront automatiquement retentees ; verifier la colonne **Last Error** pour les details
- Le nombre d'**Attempts** aide a comprendre combien de fois le systeme a tente de televerser un bundle particulier

### Stockage de la file d'attente

La base de donnees de la file d'attente est stockee comme fichier SQLite a :

```
$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite
```

Ce fichier persiste entre les sessions QGIS, donc les bundles en attente ne sont pas perdus si vous fermez QGIS.

<!-- IMAGE : Boite de dialogue de file d'attente montrant plusieurs entrees -->
> **Fig. 6** : La boite de dialogue de gestion de file d'attente avec les entrees de bundles

---

## Envoyer un site dans une salle StratiGraph

Depuis la version **5.14.0-alpha**, le bouton **Envoyer le site vers une salle...** apporte un site dans une *salle* d'un noeud StratiGraph (StratiGraph Server). Le graphe du site devient le contenu de la salle, ou EMStudio, EM Tools et les autres outils du projet le voient et y travaillent.

![Panneau StratiGraph Sync](images/32_stratigraph_sync/06_sync_panel_send_button.png)

> **Fig. 7**: Le panneau StratiGraph Sync avec le bouton **Envoyer le site vers une salle...**

### Procedure pas a pas

1. Dans le panneau **StratiGraph Sync**, cliquer sur **Envoyer le site vers une salle...**
2. **Nœud** : l'adresse du noeud, par exemple `https://noeud.example.org/em`. Elle est memorisee d'une session a l'autre. **Tester le nœud** vérifie l'adresse avant de se connecter : version et type du nœud (de terrain ou institutionnel), s'il parle la même langue que ce pyArchInit (format em.json et modèle de données ; sinon, il faut mettre à jour celui qui est en retard), si l'on peut se connecter et quels services il offre (Catalogue, images…).
3. **Site** : choisir le site. **Id de la salle** et **Titre de la salle** sont remplis a partir du nom du site et peuvent etre modifies ; l'identifiant de la salle est un seul mot, sans espaces.
4. Cliquer sur **Se connecter...** : la page de connexion du noeud s'ouvre dans le navigateur. Se connecter avec son compte et revenir dans QGIS : la ligne **Identité** affiche le nom et indique si l'on peut creer des salles. Si le nœud dispose d'un client Keycloak dédié à pyArchInit, son nom se met dans le réglage QGIS `pyArchInit/stratigraph/client_id` ; sinon le client indiqué par le nœud est utilisé.
5. Facultatif : **Plan seulement** montre ce qui serait envoye sans rien ecrire sur le noeud.
6. Cliquer sur **Envoyer le site** : le journal indique les noeuds et les aretes exportes et le resultat.

![Fenetre Envoyer le site vers une salle](images/32_stratigraph_sync/07_send_site_dialog.png)

> **Fig. 8**: La fenetre apres la connexion et l'envoi du site d'exemple a un noeud de developpement : 745 operations appliquees, 0 refusees, la base de donnees gardee comme reference

### Ce qui est envoye

- Le graphe du site entier, en un seul graphe meme quand le site compte plusieurs sondages : ainsi les relations entre unites de sondages differents voyagent avec le reste.
- Les fichiers cites par le graphe sont televerses une seule fois. Renvoyer le meme site ne duplique rien.
- **Les fichiers de base de donnees ne sont jamais televerses** (sqlite, spatialite, gpkg) : la salle n'en garde qu'une reference. Les autres sites de la base restent sur votre ordinateur.
- Le mot de passe ne passe jamais par pyArchInit : il se saisit uniquement sur la page du noeud. Le jeton d'acces reste en memoire et disparait a la fermeture de la fenetre.

### En ligne de commande

Le meme envoi sans QGIS (sans `--dry-run` il ecrit reellement ; sans `--token` il ouvre le navigateur pour la connexion) :

```bash
python scripts/stratigraph_send_site.py --db ~/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite \
    --site "Scavo archeologico" --node https://nodo.example.org/em --room scavo-2026 --dry-run
```

### Travailler avec une salle qui contient deja des donnees

Quand d'autres travaillent aussi dans la salle (EMStudio, StratiField, EM Tools), apres la connexion :

1. **Comparer avec la salle** compare le site et la salle dans les deux sens, sans rien ecrire : ce que la salle a de nouveau pour pyArchInit (nouvelles unites, definitions modifiees, relations) et ce que pyArchInit ajoute a la salle.
2. **Envoyer les modifications** envoie à la salle le travail fait ici : nouvelles unités et relations, champs modifiés ici, relations retirées ici. Ce qui n'a changé que dans la salle n'est pas touché ; un champ modifié des deux côtés est un conflit et n'est qu'affiché (voir «Synchronisation avec mémoire»).
3. **Récupérer de la salle** apporte la salle dans les fiches de pyArchInit (US, definitions, periodisation, relations), en reconnaissant chaque fiche par son identifiant. Si le pull supprimait des relations locales que la salle ne connait pas, la fenetre les liste et demande confirmation.

**Récupérer de la salle** permet aussi de reconstruire un site dans une base qui ne l'a pas : les unites reviennent avec numero, type, definitions et periodisation. Les unites de continuite (CON) ne voyagent pas : pyArchInit les regenere avec **Genera continuita**.

La salle recoit la fiche US entiere, pas seulement les champs du graphe : description, interpretation, couleur, consistance, altitudes, mesures, sondage, piece, carre, secteur, les champs de maconnerie (USM). Une fiche reconstruite depuis une salle est identique a l'originale ; les relations ne changent que dans leur ecriture (avec zone et site). Une salle envoyee avec une version precedente de pyArchInit n'a que les champs du graphe : la comparaison montre beaucoup de champs differents ; un nouveau **Envoyer le site** la complete.

**Depuis la version 5.34.0-alpha**, les champs de la fiche arrivent dans les nouvelles salles comme nœuds du graphe, comme le demande Extended Matrix ; une salle remplie avec une version précédente garde sa forme et reste utilisable. Les relations reviennent dans la langue du site même dans une base vide : avant, elles passaient en italien. **Tous ceux qui travaillent dans la même salle doivent utiliser la même version, 5.34.0-alpha ou ultérieure** : avec la 5.33.5, par exemple, une note de documentation comme « Pl. 77 » ne se voit pas. Les coches de documentation des lignes DOC, Extractor et Combinar n'arrivent pas dans une base vide.

Tout cela vaut pour SQLite comme pour PostgreSQL. Pour reconstruire un site, il suffit d'une base pyArchInit creee et vide, ouverte dans pyArchInit : **Récupérer de la salle** la remplit (site, fiches, periodisation, relations, medias). Les relations ont toujours quatre elements : type, US, zone, site.

![Comparaison avec la salle](images/32_stratigraph_sync/08_compare_with_room.png)

> **Fig. 9**: La comparaison avec une salle ou l'on a aussi travaille dans EMStudio : une nouvelle US et une definition revue dans la salle, une nouvelle US de pyArchInit a envoyer

### Photos et medias dans la salle

Les photos, videos, modeles 3D et documents lies aux fiches US voyagent avec le site, dans les deux sens. Les orthophotos et les autres rasters restent a l'ecart : ce sont des couches QGIS, pas des medias pyArchInit.

- **Envoyer le site** et **Envoyer les modifications** deposent chaque fichier dans le stockage de la salle une seule fois : un fichier que la salle a deja (meme contenu) n'est pas renvoye. Si l'original n'est plus sur le disque, la copie du dossier Resize est utilisee.
- **Récupérer de la salle** telecharge les nouveaux medias dans le dossier `stratigraph_media/<salle>` du home de pyArchInit, cree miniature et copie comme lors du chargement d'un fichier depuis la fiche et les lie a leur US, avec description et etiquettes. Un media que la base a deja (reconnu par son identifiant) n'est pas retelecharge : seul son lien est verifie.
- Les medias du mobilier, de la ceramique, des tombes et des structures restent locaux pour l'instant : la fenetre les compte.

![Une nouvelle photo envoyee a la salle](images/32_stratigraph_sync/09_room_media.png)

> **Fig. 10**: Une photo ajoutee a l'US 3 apres l'envoi du site : la comparaison la trouve et Envoyer les modifications depose le fichier et son lien

### Provenance des médias : auteur, licence, date

Chaque fichier arrive dans la salle avec sa fiche de provenance (profil `em-bucket-dtc/1`) : qui l'a fait, sous quelle licence, quand. Rien ne se remplit média par média : on le règle une fois par site, et le glisser-déposer reste comme toujours.

1. Dans la **fiche Site** (ou la fenêtre de la salle), cliquez sur **Provenance des médias…** et indiquez le **photographe par défaut** (avec l'ORCID, s'il existe) et la **licence** du site, par exemple `CC-BY-4.0`. **Appliquer maintenant aux médias sans valeurs** les écrit tout de suite dans les médias qui n'en ont pas.
2. À l'envoi, chaque média sans valeurs propres prend celles du site. L'**auteur** et la **date** écrits par l'appareil (EXIF) passent avant ; une photo sans date prend celle de la fiche US, et la fiche le déclare. Les valeurs utilisées sont écrites dans le média : une licence changée plus tard ne change pas celle des fichiers déjà déposés.
3. Les exceptions (photos d'un collègue, images d'archives) se corrigent dans le **Media Manager** : sélectionnez les miniatures, clic droit, **Provenance des médias…**. Seuls les champs remplis sont écrits. Pour une image téléchargée, indiquez l'URL ou le DOI : elle est déclarée comme « téléchargement ».
4. Les plans de fouille partent comme dessins de terrain, avec la licence du site et la date du plan (ou de la fiche US).

Si le site n'a pas de licence, **Envoyer le site** le signale avant de partir : sans licence le nœud refuse la fiche, et ces fichiers arrivent sans provenance. **Récupérer de la salle** relit depuis le nœud l'auteur, la licence et la date des nouveaux médias et les écrit dans la base. Sur un nœud avec s3dgraphy 1.6.0.dev195 ou plus récent, l'auteur sans ORCID est enregistré par son nom ; sur un nœud plus ancien il reste un nom dans la note du lot.

**Corriger la provenance sur le nœud** (fenêtre de la salle, après connexion) : ce que le nœud a déjà reçu ne change pas si vous renvoyez le même fichier. Si vous changez dans la base la licence ou l'auteur d'un média déjà déposé, ou ajoutez un ORCID, ce bouton compare la base avec le nœud, montre média par média ce qui changerait et, si vous confirmez, envoie un acte d'attribution signé par vous à la date du jour. Seuls les champs remplis sont corrigés : un champ vide ne retire rien sur le nœud. Sur un nœud antérieur à dev195, un auteur sans ORCID ne peut pas être corrigé, et la fenêtre le signale.

### Synchronisation avec mémoire

Après la première **Récupérer de la salle** (ou le premier **Envoyer le site**), pyArchInit se souvient de la salle telle qu'elle était à ce moment : la *base* commune, enregistrée dans le dossier `stratigraph_rooms` du home de pyArchInit, une par base de données, site et salle. Dès lors :

- la comparaison ne lit dans la salle **que les nouveautés** depuis la dernière synchronisation, pas tout le document ;
- chaque différence a un auteur : **modifié ici** (envoyé), **modifié dans la salle** (la récupération l'apporte), **modifié des deux côtés** (conflit, affiché avec les deux valeurs), **retiré dans la salle** (retiré aussi ici), **retiré ici** (envoyé) ;
- **Récupérer de la salle** n'écrase jamais en silence le travail pas encore envoyé : s'il y a des modifications locales, des conflits, des relations retirées ici, la fenêtre les liste et conseille de les envoyer d'abord. Dans un conflit confirmé, la valeur de la salle l'emporte.
- les champs que pyArchInit **calcule** (ordre stratigraphique, code de période, datation) ne sont jamais des modifications ni des conflits : à la fin de la récupération pyArchInit les recalcule tout seul, comme les boutons de la fiche US ;
- **les relations sont un ensemble** : celles ajoutées ici et pas encore envoyées restent après la récupération, avec celles que d'autres ont ajoutées dans la salle ;
- si vous confirmez une récupération qui remplace des valeurs locales, ces valeurs **ne sont pas perdues** : **Restaurer les valeurs remplacées** les remet, et elles redeviennent des modifications à envoyer.

Les unités que la récupération laisse de côté à dessein (les continuités CON générées et leurs médias) restent dans la salle et ne comptent pas comme des suppressions. Cela fonctionne de la même façon avec SQLite et PostgreSQL.

![Comparaison à trois voies](images/32_stratigraph_sync/10_three_way_compare.png)

> **Fig. 11**: La comparaison après une synchronisation : un champ modifié ici à envoyer, un modifié dans la salle à récupérer, un conflit sur le même champ


### Ce qui a changé dans la salle

Le bouton **Ce qui a changé dans la salle** (fenêtre de la salle, après connexion) montre les modifications arrivées dans la salle **après ton dernier « Envoyer le site » ou « Récupérer de la salle »**, écrites comme on lit une fiche :

- en haut, combien de **modifications**, sur combien d'**unités**, par combien de **personnes**, et qui a écrit (toi, ou le nom d'un collègue si le nœud le connaît, sinon son ORCID) avec l'heure de la dernière modification ;
- **une carte par unité** (US 2 · zone 1) : pour chaque champ le nom de la fiche US, l'**ancienne valeur barrée → la nouvelle en gras**, qui et quand ; les relations comme voix de la fiche (« ＋ US 6 couvre US 8 ») ; les photos ajoutées ; les nouvelles unités ;
- pour chaque modification un état en couleur : **À télécharger** (l'ancienne valeur est encore ici), **Déjà dans ta base**, **Modifié aussi par toi** (une troisième valeur est ici, montrée dessous : « chez toi maintenant : … »).

La fenêtre lit seulement : elle n'écrit rien, ni ici ni sur le nœud. Pour amener les modifications dans ta base : **Comparer avec la salle**, puis **Récupérer de la salle**. Les modifications techniques du graphe (lieux, actes, plans, liens) sont comptées en bas, sans être listées. Si le nœud ne conserve plus les opérations depuis ce moment, la fenêtre le dit : la comparaison complète s'applique alors.

![Ce qui a changé dans la salle](images/32_stratigraph_sync/11_room_changes.png)

> **Fig. 12**: La fenêtre « Ce qui a changé dans la salle » : trois unités, un conflit sur la couleur, une relation ajoutée

### Résultat de l'envoi, fiche par fiche

Après **Envoyer le site** ou **Envoyer les modifications**, le journal indique combien d'opérations la salle a prises. Si quelque chose ne s'est pas passé comme prévu, le tableau **Résultat de l'envoi, fiche par fiche** s'ouvre à part : chaque ligne donne la fiche (US 12), quoi (un champ, une relation, une nouvelle fiche), le résultat et pourquoi. Par exemple : *la salle a une valeur plus récente*, *la fiche n'est plus dans la salle*, *langue non valide*, *ton profil ne peut pas écrire cela dans la salle*. Il montre aussi les champs où **ta valeur a remplacé celle d'un collègue**, avec qui, quand et la valeur qui n'est plus là. Les opérations que la salle avait déjà sont seulement comptées. **Copier le tableau** le met dans le presse-papiers, à coller dans un tableur ou un message.

Ce que la salle n'a pas accepté reste une modification locale : elle réapparaît au prochain **Comparer avec la salle**.

### Sans réseau ou avec l'accès expiré

Le travail est toujours dans la base de données ; la salle n'est que sa destination. Si le nœud ne répond pas (pas de réseau, nœud éteint), la fenêtre le dit, garde l'accès et marque la salle **en attente** : l'enregistrement continue. Si le nœud n'accepte plus l'accès, la fenêtre ferme la session et demande de se reconnecter. Dans les deux cas rien n'est perdu et rien n'est à refaire : quand le réseau revient, **Comparer avec la salle** retrouve les modifications à envoyer.

Le panneau StratiGraph liste sous son bouton les salles en attente et, quand la connexion revient, l'écrit dans le journal d'activité. La marque disparaît au premier échange réussi avec la salle.

### Chercher dans le Catalogue du nœud

Le **Catalogue** est la liste des études publiées sur un nœud StratiGraph. Dans la fenêtre de la salle, **Chercher dans le Catalogue…** ouvre une fenêtre qui cherche déjà le nom du site ; on peut changer le texte (titres, auteurs et lieux), la licence, le type (site ou paysage) et la vue (liste ou **par jumeau numérique** : une campagne à côté de l'autre sur le même monument). Pour chaque étude le tableau montre code, titre, lieu, dates, auteurs avec ORCID, licence et **qui la voit**.

- **Lire dans le navigateur** ouvre l'étude comme un récit, sur la page du Catalogue.
- **Télécharger em.json…** enregistre l'étude, le fichier qu'ouvrent EMStudio, EM Tools et pyArchInit.
- **Importer dans pyArchInit…** la télécharge et ouvre l'import em.json de pyArchInit sur ce fichier, avec le nom du site déjà proposé : **Anteprima** (aperçu), puis **Applica** (appliquer). Photos et modèles 3D restent sur le nœud.

**Jumeaux numériques** interroge le registre du Catalogue : existe-t-il déjà un jumeau numérique de ce que tu fouilles ? Le registre suggère, il n'oblige jamais, et dit quels registres il a interrogés. Après la connexion, la fenêtre de la salle le demande d'elle-même et, si le Catalogue connaît un jumeau qui ressemble au site, l'écrit dans le journal.

Qui voit quoi, c'est le Catalogue qui le décide. Sans connexion on ne voit que les études publiques ; après **Se connecter** dans la fenêtre de la salle on voit aussi les fiches des études restreintes, mais le contenu d'une étude non publique ne s'ouvre qu'à ceux qui ont un rôle dans sa salle. La fenêtre dit dans quel cas on est.

### Géométries : site, sondages, zones et creusements

Avec le site voyagent aussi les dessins des couches SIG de pyArchInit, comme empreintes dans leur propre système de référence : le polygone du **site** (`pyarchinit_siti_polygonal`), les **sondages** (`pyarchinit_sondaggi`), **zones et secteurs** (`pyarchinit_ripartizioni_spaziali`) et les **creusements**, c'est-à-dire les US négatives (`pyunitastratigrafiche`). Ils partent de SQLite et de PostGIS.

**Récupérer de la salle** les réécrit dans les couches, SpatiaLite ou PostGIS, dans le système de référence de la couche : un élément manquant est ajouté, un élément identique n'est pas touché, et un élément **dessiné autrement ici reste tel quel** et est signalé : la récupération n'écrase jamais un dessin local.

Orthophotos et rasters restent dans QGIS.

### Plans de fouille : les polygones des US positives

Les polygones des US positives ne sont pas la géométrie de l'unité (pour l'Extended Matrix c'est le modèle 3D) mais sa **documentation** : ils voyagent comme **plans de fouille**, sous la forme convenue avec l'équipe de s3dgraphy.

- Le site a **un seul document**, «Piante di scavo · *site*», qui reste ouvert tant que la fouille continue.
- Chaque **plan** est l'ensemble des polygones dessinés pour une US à une date, dans la couche des US ou dans celle des USM. Dans la salle c'est un modèle de représentation documentaire (RMDoc) du document, lié à son US.
- La géométrie est un **fichier GeoJSON** avec son système de référence, un par plan, téléversé dans le stockage de la salle comme les photos. Le graphe ne porte que le nœud, ses liens et l'adresse du fichier.

**Envoyer le site** envoie les plans avec les fiches. **Récupérer de la salle** télécharge ceux qui manquent ici et les écrit dans les couches `pyunitastratigrafiche` et `pyunitastratigrafiche_usm`, avec leurs colonnes (type, dessinateur, date…). Un plan qui existe déjà ici, identique ou non, n'est jamais touché : un plan différent est signalé dans le journal. Un polygone dessiné sur une US que les fiches n'ont pas reste dehors, et le journal le dit.

Les plans sont de la documentation, pas des fiches : ils n'apparaissent jamais parmi les modifications à envoyer. Un nouveau plan dessiné ici rejoint la salle avec un nouvel **Envoyer le site**.

### Problemes frequents

| Message | Que faire |
|---------|-----------|
| `401` ou connexion expiree | La session se renouvelle d'elle-meme pendant le travail ; si elle a completement expire (de longues heures sans usage), cliquer de nouveau sur **Se connecter...** |
| ⚠ «Le numéro … appartient à plusieurs unités» | Dans la même zone deux unités ont le même numéro et un type différent : les relations désignent une unité seulement par numéro, zone et site, donc dans la salle elles atteignent les deux. Renuméroter l'une d'elles avant l'envoi |
| `403` / *may create rooms: False* | Le compte n'a pas de role dans la salle ou ne peut pas creer de salles : demander a l'administrateur du noeud |
| `CERTIFICATE_VERIFY_FAILED` | Le noeud utilise un certificat local (noeud de developpement ou de terrain) : installer son autorite de certification sur l'ordinateur, ou utiliser `--ca-file` en ligne de commande |
| `409 ... already declared` | La salle existe et appartient a un autre utilisateur : choisir un autre identifiant |

---

## Configuration

### URL de Health Check

Le systeme utilise une URL de health check pour determiner la connectivite avec le serveur StratiGraph. Vous pouvez la configurer dans les parametres QGIS :

| Parametre | Cle | Par defaut |
|-----------|-----|------------|
| URL Health check | `pyArchInit/stratigraph/health_check_url` | `http://localhost:8080/health` |

Pour modifier l'URL de health check :

1. Ouvrir **QGIS** -> **Preferences** -> **Options** (ou utiliser la console Python de QGIS)
2. Naviguer vers les parametres PyArchInit ou configurer via :

```python
from qgis.core import QgsSettings
s = QgsSettings()
s.setValue("pyArchInit/stratigraph/health_check_url", "https://votre-serveur.exemple.fr/health")
```

### Intervalle de verification

L'intervalle de verification de connectivite par defaut est de **30 secondes**. Ceci peut egalement etre configure via QgsSettings.

---

## Depannage

### Le panneau n'apparait pas

- S'assurer d'utiliser PyArchInit version **5.0.2-alpha** ou ulterieure
- Verifier que le bouton StratiGraph Sync est visible dans la barre d'outils
- Essayer de desactiver et reactiver le bouton
- Verifier **Vue** -> **Panneaux** dans QGIS pour voir si le dock widget est liste

### L'indicateur de connexion affiche toujours "Offline"

- Verifier que le serveur StratiGraph fonctionne et est accessible
- Verifier l'URL de health check dans les parametres (par defaut : `http://localhost:8080/health`)
- Tester l'URL manuellement dans un navigateur ou avec `curl` :

```bash
curl http://localhost:8080/health
```

- Si le serveur est sur une autre machine, s'assurer qu'aucune regle de pare-feu ne bloque la connexion

### L'exportation du bundle echoue

- S'assurer que la base de donnees est connectee et accessible
- Verifier que vos enregistrements ont des UUID valides (Tutorial 31)
- Consulter le journal d'activite pour les messages d'erreur specifiques
- S'assurer qu'il y a suffisamment d'espace disque pour le fichier bundle

### La synchronisation echoue a repetition

- Verifier la colonne **Last Error** dans la boite de dialogue de file d'attente pour les details
- Causes courantes :
  - Le serveur est temporairement indisponible (le systeme retentera automatiquement)
  - Problemes de connectivite reseau
  - Le serveur a rejete le bundle (verifier les logs du serveur)
- Si un bundle echoue constamment apres de nombreuses tentatives, envisager de le reexporter

### Problemes avec la base de donnees de la file d'attente

- La base de donnees de la file d'attente se trouve a `$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite`
- Si elle est corrompue, vous pouvez la supprimer en toute securite -- les bundles en attente seront perdus, mais peuvent etre reexportes
- Sauvegarder ce fichier si vous devez preserver l'etat de la file d'attente

---

## Questions Frequentes

### Ai-je besoin d'internet pour utiliser PyArchInit ?

**Non.** PyArchInit est entierement fonctionnel hors ligne. Le panneau StratiGraph Sync ne gere que la synchronisation avec le serveur StratiGraph. Vous pouvez travailler entierement hors ligne et exporter/synchroniser quand vous etes pret.

### Que se passe-t-il si je ferme QGIS avec des bundles en attente ?

Les bundles en attente sont sauvegardes dans la base de donnees de la file d'attente et seront disponibles au redemarrage de QGIS. Le systeme reprend la synchronisation automatiquement lorsque la connectivite est retablie.

### Puis-je exporter plusieurs bundles ?

Oui. Chaque fois que vous cliquez sur "Exporter le paquet", un nouveau bundle est cree et ajoute a la file d'attente. Plusieurs bundles peuvent etre mis en file d'attente et seront televerses sequentiellement.

### Comment savoir si mes donnees ont ete synchronisees ?

Verifier l'indicateur de **derniere synchronisation** dans le panneau pour le resultat le plus recent. Vous pouvez egalement ouvrir la boite de dialogue **File...** pour voir l'etat de chaque bundle individuel.

### StratiGraph Sync fonctionne-t-il avec PostgreSQL et SQLite ?

Oui. Le systeme de synchronisation fonctionne avec les deux backends de base de donnees pris en charge par PyArchInit. Les bundles sont exportes dans un format independant de la base de donnees.

### Quelle est la relation entre les UUID et la synchronisation ?

Les UUID (Tutorial 31) fournissent les identifiants stables qui rendent la synchronisation possible. Chaque entite dans un bundle est identifiee par son UUID, permettant au serveur de faire correspondre, creer ou mettre a jour correctement les enregistrements.

---

*Documentation PyArchInit - StratiGraph Sync*
*Version : 5.0.2-alpha*
*Derniere mise a jour : Fevrier 2026*

---

## Animation Interactive

Explorez l'animation interactive pour en savoir plus sur ce sujet.

[Ouvrir l'Animation Interactive](../../animations/stratigraph_sync_animation.html)
