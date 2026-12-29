# Tutorial 13 : Gestion du Thésaurus

## Introduction

Le **Thésaurus** de PyArchInit est le système centralisé pour la gestion des vocabulaires contrôlés. Il permet de définir et maintenir les listes de valeurs utilisées dans toutes les fiches du plugin, garantissant la cohérence terminologique et facilitant la recherche.

### Fonctions Principales

- Gestion des vocabulaires pour chaque fiche
- Support multilingue
- Sigles et descriptions étendues
- Intégration avec GPT pour suggestions
- Import/export depuis fichiers CSV

---

## Accès au Thésaurus

### Via Menu
1. Menu **PyArchInit** dans la barre de menus de QGIS
2. Sélectionner **Thésaurus** (ou **Thesaurus form**)

### Via Toolbar
1. Repérer la toolbar PyArchInit
2. Cliquer sur l'icône **Thésaurus** (livre/dictionnaire)

---

## Aperçu de l'Interface

### Zones Principales

| # | Zone | Description |
|---|------|-------------|
| 1 | Toolbar DBMS | Navigation, recherche, sauvegarde |
| 2 | Sélection Table | Choix de la fiche à configurer |
| 3 | Champs Sigle | Code, extension, typologie |
| 4 | Description | Description détaillée du terme |
| 5 | Langue | Sélection de la langue |
| 6 | Outils | Import CSV, suggestions GPT |

---

## Champs du Thésaurus

### Nom Table

**Champ** : `comboBox_nome_tabella`
**Base de données** : `nome_tabella`

Sélectionne la fiche pour laquelle définir les valeurs.

**Tables disponibles :**
| Table | Description |
|-------|-------------|
| `us_table` | Fiche US/USM |
| `site_table` | Fiche Site |
| `periodizzazione_table` | Périodisation |
| `inventario_materiali_table` | Inventaire Matériaux |
| `pottery_table` | Fiche Pottery |
| `campioni_table` | Fiche Échantillons |
| `documentazione_table` | Documentation |
| `tomba_table` | Fiche Tombe |
| `individui_table` | Fiche Individus |
| `fauna_table` | Archéozoologie |
| `ut_table` | Fiche UT |

### Sigle

**Champ** : `comboBox_sigla`
**Base de données** : `sigla`

Code court/abréviation du terme.

**Exemples :**
- `MR` pour Mur
- `US` pour Unité Stratigraphique
- `CR` pour Céramique

### Sigle Étendu

**Champ** : `comboBox_sigla_estesa`
**Base de données** : `sigla_estesa`

Forme complète du terme.

**Exemples :**
- `Mur périmétrique`
- `Unité Stratigraphique`
- `Céramique commune`

### Description

**Champ** : `textEdit_descrizione_sigla`
**Base de données** : `descrizione`

Description détaillée du terme, définition, notes d'utilisation.

### Typologie Sigle

**Champ** : `comboBox_tipologia_sigla`
**Base de données** : `tipologia_sigla`

Code numérique qui identifie le champ de destination.

**Structure des codes :**
```
X.Y où :
X = numéro de fiche (1 Site, 2 US/USM, 3 Inventaire matériaux, 4 Échantillons, 6 Structure,
    7 Tombe, 8 Individus, 9 Documentation, 10 TMA, 11 Pottery, 12 UT, 13 Faune)
Y = numéro de champ
```

**Exemples pour us_table :**
| Code | Champ |
|------|-------|
| 2.1 | Secteur |
| 2.3 | Définition stratigraphique |
| 2.4 | Définition interprétée |

### Langue

**Champ** : `comboBox_lingua`
**Base de données** : `lingua`

Langue du terme.

**Langues supportées :**
- IT (Italien)
- EN_US (Anglais)
- DE (Allemand)
- FR (Français)
- ES (Espagnol)
- AR (Arabe)
- CA (Catalan)
- RO (Roumain)
- PT (Portugais)
- EL (Grec)
- PL (Polonais)

---

## Champs Hiérarchie

### ID Parent

**Champ** : `comboBox_id_parent`
**Base de données** : `id_parent`

ID du terme parent (pour structures hiérarchiques).

### Parent Sigle

**Champ** : `comboBox_parent_sigla`
**Base de données** : `parent_sigla`

Sigle du terme parent.

### Niveau Hiérarchie

**Champ** : `spinBox_hierarchy`
**Base de données** : `hierarchy_level`

Niveau dans la hiérarchie (0=racine, 1=premier niveau, etc.).

---

## Fonctionnalités Spéciales

### Votre thésaurus et les autres langues

Le thésaurus appartient au projet. Une nouvelle base de données est **vide** ; les entrées d'exemple, en 11 langues, se trouvent uniquement dans la base d'exemple (`resources/dbfiles/pyarchinit_db.sqlite`) : on peut les utiliser, les compléter, les modifier ou tout effacer et recommencer. Le plugin n'ajoute jamais d'entrées de lui-même.

**Termes écrits dans une autre langue.** Les listes déroulantes montrent d'abord les entrées dans la langue de QGIS, puis celles qui n'existent que dans une autre langue, signalées par son code : `Strato di cenere (it)`. L'indication n'apparaît qu'à l'écran : la fiche enregistre `Strato di cenere`.

**Ajouter une traduction.** Ouvrez une entrée, appuyez sur le bouton, choisissez la langue et saisissez le terme et la description : la nouvelle entrée a le même **sigle**, qui relie les traductions. Pour les entrées d'exemple, la traduction est déjà proposée. Quand on change le sigle ou supprime une entrée, la fiche demande s'il faut faire de même pour ses traductions.

**Un sigle par terme.** Si deux termes d'une même liste ont le même sigle, leurs traductions ne peuvent pas être reliées.

### Importer depuis SKOS

Le bouton **Importer depuis SKOS** apporte dans votre thésaurus les termes de pyArchInit publiés dans le dépôt de vocabulaires d'Extended Matrix. C'est pratique pour une nouvelle base de données, qui est vide au départ.

1. Choisissez la fiche et appuyez sur **Télécharger depuis le dépôt**, ou ouvrez un fichier `.ttl` avec **Ouvrir un fichier…**.
2. Choisissez les listes et les langues. À côté de chaque langue figure le nombre de termes de la source.
3. Vérifiez l'aperçu et décochez ce que vous ne voulez pas.
4. Appuyez sur **Importer** et confirmez.

Rien n'est écrit avant votre confirmation, et vos entrées restent telles quelles. **Différente de la vôtre** : l'entrée n'est pas sélectionnée ; si vous la sélectionnez, le texte de la source remplace le vôtre. **Sigle ambigu** : le sigle désigne plusieurs termes et l'entrée n'est pas importée. Les traductions prennent le sigle que vous utilisez déjà. Une entrée supprimée est de nouveau proposée comme nouvelle. Les entrées retirées du vocabulaire ne sont pas proposées ; celles déjà présentes dans votre thésaurus restent.

### Suggestions GPT

Le bouton "Suggestions" utilise OpenAI GPT pour :
- Générer des descriptions automatiques
- Fournir des liens Wikipedia de référence
- Suggérer des définitions en contexte archéologique

**Utilisation :**
1. Sélectionner ou insérer un terme dans "Sigle étendu"
2. Cliquer sur "Suggestions"
3. Sélectionner le modèle GPT
4. Attendre la génération
5. Révision et sauvegarde

**Note :** Nécessite une clé API OpenAI configurée.

### Import CSV

Pour les bases de données SQLite, il est possible d'importer des vocabulaires depuis des fichiers CSV.

**Format CSV requis :**
```text
nome_tabella,sigla,sigla_estesa,descrizione,tipologia_sigla,lingua
us_table,MR,Mur,Structure murale,2.4,FR
us_table,PV,Sol,Surface de circulation,2.4,FR
```

**Procédure :**
1. Cliquer sur "Import CSV"
2. Sélectionner le fichier
3. Confirmer l'importation
4. Vérifier les données importées

---

## Workflow Opérationnel

### Ajout d'un Nouveau Terme

1. **Ouverture Thésaurus**
   - Via menu ou toolbar

2. **Nouveau record**
   - Cliquer sur "New Record"

3. **Sélection table**
   ```
   Nom table : us_table
   ```

4. **Définition terme**
   ```
   Sigle : PZ
   Sigle étendu : Puits
   Typologie sigle : 2.4
   Langue : FR
   ```

5. **Description**
   ```
   Structure creusée dans le sol pour
   l'approvisionnement en eau.
   Généralement de forme circulaire
   avec revêtement en pierre ou briques.
   ```

6. **Sauvegarde**
   - Cliquer sur "Save"

### Recherche de Termes

1. Cliquer sur "New Search"
2. Remplir les critères :
   - Nom table
   - Sigle ou sigle étendu
   - Langue
3. Cliquer sur "Search"
4. Naviguer parmi les résultats

### Modification d'un Terme Existant

1. Rechercher le terme à modifier
2. Modifier les champs nécessaires
3. Cliquer sur "Save"

---

## Organisation des Codes Typologie

### Les Codes des Fiches

Les codes ne se choisissent pas : chaque liste déroulante d'une fiche lit son propre code, fixe. Quelques exemples — la liste complète, fiche par fiche, s'ouvre depuis la fenêtre du Thésaurus avec le bouton **Voir liste des codes** :

**site_table (1.x) :**
| Code | Champ |
|------|-------|
| 1.1 | Définition du site |
| 1.2 | Nation |
| 1.3 | Région |
| 1.4 | Province |
| 1.5 | Commune |

**us_table (2.x) :**
| Code | Champ |
|------|-------|
| 2.1 | Secteur |
| 2.3 | Définition stratigraphique |
| 2.4 | Définition interprétée |
| 2.8 | Méthode de fouille |

**inventario_materiali_table (3.x) :**
| Code | Champ |
|------|-------|
| 3.1 | Type objet |
| 3.2 | Classe matériau |
| 3.3 | Définition |

**pottery_table (11.x) :**
| Code | Champ |
|------|-------|
| 11.1 | Fabric |
| 11.4 | Forme |
| 11.6 | Ware |

---

## Bonnes Pratiques

### Cohérence Terminologique

- Utiliser toujours les mêmes termes pour les mêmes concepts
- Éviter les synonymes non documentés
- Documenter les conventions adoptées

### Multilingue

- Créer les termes dans toutes les langues nécessaires
- Maintenir les correspondances entre langues
- Utiliser les traductions officielles quand disponibles

### Hiérarchie

- Utiliser la structure hiérarchique pour les termes corrélés
- Définir clairement les niveaux
- Documenter les relations

### Maintenance

- Réviser périodiquement les vocabulaires
- Éliminer les termes obsolètes
- Mettre à jour les descriptions

---

## Résolution des Problèmes

### Problème : Terme non visible dans les ComboBox

**Cause :** Code typologie erroné ou langue non correspondante.

**Solution :**
1. Vérifier le code tipologia_sigla
2. Contrôler la langue configurée
3. Vérifier que le record est sauvegardé

### Problème : Import CSV échoué

**Cause :** Format de fichier incorrect.

**Solution :**
1. Vérifier la structure du CSV
2. Contrôler les délimiteurs (virgule)
3. Vérifier l'encodage (UTF-8)

### Problème : Suggestions GPT ne fonctionnent pas

**Cause :** Clé API manquante ou non valide.

**Solution :**
1. Vérifier la configuration de la clé API
2. Contrôler la connexion internet
3. Vérifier le crédit OpenAI

---

## Références

### Base de données

- **Table** : `pyarchinit_thesaurus_sigle`
- **Classe mapper** : `PYARCHINIT_THESAURUS_SIGLE`
- **ID** : `id_thesaurus_sigle`

### Fichiers Source

- **UI** : `gui/ui/Thesaurus.ui`
- **Contrôleur** : `tabs/Thesaurus.py`

---

## Vidéo Tutorial

### Gestion des Vocabulaires
**Durée** : 10-12 minutes
- Structure du thésaurus
- Ajout de termes
- Organisation des codes

`[Placeholder vidéo : video_thesaurus_gestion.mp4]`

### Multilingue et Import
**Durée** : 8-10 minutes
- Configuration des langues
- Import depuis CSV
- Suggestions GPT

`[Placeholder vidéo : video_thesaurus_avance.mp4]`

---

*Dernière mise à jour : Janvier 2026*
*PyArchInit - Système de Gestion des Données Archéologiques*

---

## Animation Interactive

Explorez l'animation interactive pour en savoir plus sur ce sujet.

[Ouvrir l'Animation Interactive](../../animations/pyarchinit_thesaurus_animation.html)
