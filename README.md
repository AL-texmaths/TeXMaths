src/

├── app/
│   ├── context.py
│   ├── paths.py
│   ├── config.py
│   └── startup.py
│
├── models/
│   ├── document.py
│   ├── search_filters.py
│   └── settings.py
│
├── services/
│   ├── document_repository.py
│   ├── search_service.py
│   ├── preview_service.py
│   ├── process_service.py
│   ├── theme_service.py
│   ├── database_service.py
│   └── katex_service.py
│
├── controllers/
│   ├── search_controller.py
│   ├── database_controller.py
│   └── document_controller.py
│
├── workers/
│   └── database_worker.py
│
├── views/
│   ├── main_window.py
│   │
│   ├── tabs/
│   │   ├── search_tab.py
│   │   └── settings_tab.py
│   │
│   ├── widgets/
│   │   ├── search_bar.py
│   │   ├── results_list.py
│   │   ├── pdf_viewer.py
│   │   ├── metadata_view.py
│   │   ├── filters_panel.py
│   │   └── console_widget.py
│   │
│   └── dialogs/
│
├── external/
│
└── main.py

## Demi-droite graduée

Avec `texmaths-tikz`, la commande
`\demidroitegraduee[max=2, subdivisions=1, echelle=1]` trace une demi-droite
étiquetée de 0 à `max`, prolongée d'une unité jusqu'à la flèche. Les options
indiquées sont les valeurs par défaut ; `subdivisions` est le nombre de parts
par unité : `1` ne trace aucune graduation intermédiaire. `max` doit être un
entier positif ou nul et `subdivisions` un entier strictement positif.
L'ancienne syntaxe `\demidroitegraduee{max}{subdivisions}{echelle}` reste
utilisable.

## Filtres de recherche des documents PDF

Dans l'onglet « Documents », le bouton « Filtres » ouvre les sélections de
types et de champs recherchés. « Seul » sélectionne un élément exclusivement ;
« Tous », « Aucun » et « Réinitialiser les filtres » permettent de modifier
rapidement les sélections. Le point sur le bouton indique un filtre
personnalisé et son info-bulle résume les éléments actifs.

Sélectionner un exercice affiche sous celui-ci ses versions disponibles en
gris. Elles restent accessibles lors de leur sélection et disparaissent au
changement de document. Leur aperçu et leur menu utilisent leurs propres
fichiers TeX et PDF ; leurs métadonnées proviennent de l'exercice DATA.

Les sélections sont enregistrées automatiquement dans la configuration
utilisateur. Une catégorie réglée sur « Tous » inclut aussi les nouveaux
éléments ; dans une sélection personnalisée, les nouveaux éléments restent
décochés et les éléments temporairement absents restent mémorisés.

## Recherche d'énoncés

L'onglet « Énoncés » recherche sans distinction de casse par expression
régulière dans le type, le nom et le contenu LaTeX des fichiers situés dans
`data/latex/enonces/<type>/`. Un filtre limite la recherche à un type ;
« Actualiser » recharge les fichiers après une modification sur disque.
Le raccourci Ctrl+3 ouvre cet onglet (Ctrl+" sur un clavier AZERTY).
La prévisualisation utilise KaTeX pour les formules et traite les commandes
de mise en forme courantes. Les constructions non prises en charge, notamment
TikZ, ne sont pas dessinées : le source LaTeX reste accessible sous l'aperçu.

## Suivi de préparation des chapitres

Lancer `python3 -m src.suivi_preparation` depuis la racine du projet. Une page
s'ouvre dans le navigateur à l'adresse <http://127.0.0.1:8765/> ; laisser la
commande active pendant son utilisation et l'arrêter avec Ctrl+C.
Sous Windows, utiliser `py -m src.suivi_preparation` depuis la racine du projet.
Dans VS Code, la tâche « Suivi de préparation des chapitres » lance le serveur
sans afficher le terminal. Utiliser « Tâches : Terminer la tâche » pour
l'arrêter ; le terminal reste consultable en cas d'erreur.
Pour cette tâche, Windows utilise `.venv\Scripts\python.exe`, ou à défaut
`..\..\Programmes\Python\python.exe` comme les autres tâches du projet.
L'onglet « Paramètres » permet de choisir l'ouverture automatique dans le
navigateur par défaut ou l'ouverture manuelle. Le choix, enregistré dans
`data/suivi-preparation-config.json`, prend effet au prochain lancement.
Pour ouvrir manuellement dans VS Code, lancer la tâche, puis utiliser la
palette de commandes « Simple Browser: Show » et saisir
`http://127.0.0.1:8765/`.

Les tâches sont enregistrées automatiquement dans
`data/suivi-preparation.json`. Les fichiers JSON de `data/progressions/` sont
relus à l'ouverture et avec le bouton « Actualiser les progressions ».
Les chapitres disparus sont conservés et signalés : un renommage de fichier,
de niveau ou de chapitre est considéré comme une disparition et une création.
Un chapitre terminé est automatiquement replié mais reste consultable.
Le pliage de chaque chapitre et les actions « Tout replier » et « Tout
déplier » sont enregistrés dans `data/suivi-preparation.json` et conservés au
prochain lancement, quel que soit le navigateur.
Les cases des fichiers masquent leurs chapitres sans supprimer leur suivi ;
leur sélection est mémorisée dans `data/suivi-preparation.json` et réutilisée
au prochain lancement, quel que soit le navigateur.

## Dépendances externes

Les exécutables suivants doivent être installés et accessibles via le `PATH` :

| Outil | Utilisation |
|-------|-------------|
| ImageMagick (`magick`) | Conversion d'images et de GIF |
| FFmpeg (`ffmpeg`) | Encodage et traitement des vidéos |

## Création d'un document

La tâche VS Code **make new doc** demande le type puis le nom du document.
Pour `activite`, `flash` et `diapo`, le nom contient uniquement des lettres
non accentuées, des chiffres et des underscores. Pour `exercice` et `dnbqcm`,
laisser le nom vide : leur identifiant est attribué automatiquement.

En ligne de commande, utiliser par exemple
`python -m src.make_new_doc activite --doc-name=carre_magique`.
L'option `--doc-name` est requise pour `activite`, `flash` et `diapo`.

## Fiches de remédiation

Depuis la racine du projet :

```bash
python -m src.remediation_sheet --exercices competences/6e/remediation_placer_fraction.json --results ../TableauDC/devoirs_surveilles/output/6EME_G2_DS4_anonyme.ods --output data/latex/remediation/fiches.tex --compile
```

Ajouter `--double` pour disposer les exercices sur deux colonnes ; sans cette
option, ils restent sur une seule colonne. Les exercices doivent être adaptés
à la largeur réduite des colonnes. Pour l'utiliser avec la tâche VS Code,
ajouter `"--double"` aux arguments de cette tâche.

Dans VS Code, la tâche **Générer les fiches de remédiation** permet de choisir
le JSON dans `competences/` et le classeur ODS dans
`../TableauDC/devoirs_surveilles/output/`, depuis les listes de sélection.
Elle compile le document et crée le fichier
`data/latex/remediation/<nom-du-classeur>_remediation.tex`. Elle nécessite
l'extension recommandée **Command Variable** (`rioj7.command-variable`).
Pour chaque fichier d'exercice absent parmi tous les codes du JSON, le script
affiche un avertissement sans interrompre la génération ; la compilation peut
toutefois échouer si un exercice sélectionné est absent.

Le classeur ODS doit avoir une feuille `CORRECTION` dont les cinq premières
colonnes sont `ID`, `Nom`, `Thème`, `Compétence`, `Niveau`. Enregistrer le
classeur après recalcul des formules : le script lit leurs valeurs enregistrées.
Les libellés de compétences doivent correspondre exactement aux clés du JSON.
Dans l'exemple fourni, corriger `gaduée` en `graduée` dans le JSON et adapter
ou retirer la compétence sur l'encadrement d'un nombre décimal, absente de ce
classeur, avant de lancer la commande.
Les niveaux `Non acquis`, `Fragile`, `En cours d'acquisition`, `Satisfaisant`
et `Très satisfaisant` utilisent respectivement les codes `NA`, `F`, `ECA`,
`S` et `TS`.
Dans `id`, une clé comme `ECA/S` ou `NA/F/ECA` associe la même liste à tous
les niveaux indiqués, dans n'importe quel ordre. Une liste propre à un niveau
est prioritaire, même si elle est vide. En son absence, le niveau ne peut
appartenir qu'à un seul regroupement : un chevauchement est signalé comme une
erreur. Sans liste propre ni regroupement, la compétence est ignorée pour ce
niveau.
Pour ajouter un niveau, ajouter une entrée `"Libellé exact du classeur": "CODE"`
au dictionnaire `LEVELS` dans `src/remediation_sheet.py`, puis utiliser `CODE`
dans les objets `id` du JSON. Choisir un code différent de ceux existants,
sans `/` ; les libellés et les codes sont sensibles à la casse.
Chaque liste contient des identifiants tels que `0985-c`, dans l'ordre souhaité.
Un exercice présent dans plusieurs listes n'apparaît qu'une fois par élève.

Un élève ayant le niveau `Absent` pour une compétence est exclu des fiches,
même si cette compétence ne figure pas dans le JSON.
Pour les autres élèves, toute compétence ou tout niveau manquant dans le classeur, ainsi qu'un résultat en double, est
signalé avant l'écriture du fichier. La commande génère une fiche par élève,
avec un tableau de compétences à compléter et tous les exercices correspondant
à ses résultats. La numérotation des pages repart à 1 pour chaque élève.
Une page blanche est ajoutée si nécessaire à la fin de chaque fiche pour
faciliter l'impression recto-verso.
Les exercices sont séparés et restent sur une seule page
lorsque leur hauteur le permet. Un exercice plus haut qu'une page peut être
coupé : un avertissement est alors affiché lors de la compilation.
Sans `--compile`, seul le fichier `.tex` est créé ; avec cette
option, la recette `latexmk` de VS Code est appliquée et `latexmk` et LuaLaTeX
doivent être accessibles dans le `PATH`.

## Feuilles d'exercices du classeur

Dans un environnement `exercices`, `\exosheet` crée par défaut une feuille
simple en A5 paysage. L'option `format=A4` sélectionne le format A4 portrait ;
`type=double` dispose deux listes côte à côte. L'option `title` remplace
l'en-tête par un titre encadré, répété sur les pages suivantes.

```latex
\exosheet[format=A4,title={Mon titre}]{0334-c,0334-d}
\exosheet[type=double,format=A4]{0335-c,0335-d}{0335-e}
```

Les commandes `\simplesheet`, `\doublesheet` et `\afoursheet` restent
compatibles. Les trois acceptent `title` ; les deux premières acceptent
également `format=A4`. Sans option, elles conservent leurs formats habituels.

## Index des documents du classeur

La compilation de `data/latex/main.tex` produit `main-exercices.csv`, en UTF-8.
Chaque ligne décrit une référence déclarée dans une séquence, y compris si
celle-ci est masquée :

- `type` : `exercice` ou `activite` ;
- `id` : identifiant de base de l'exercice ou identifiant complet de l'activité ;
- `reference` : identifiant complet de la version de l'exercice ou de l'activité ;
- `niveau`, `sequence`, `cle_sequence` : emplacement dans le classeur ;
- `utilisation` : `feuille`, `evaluation` ou `activite` ;
- `masquee` : `1` si la séquence est masquée, `0` sinon.

Une référence utilisée plusieurs fois produit plusieurs lignes. Dans une
évaluation AB, un exercice sans suffixe est indexé pour chaque sujet avec la
version correspondante (`a` ou `b`), ou `c` lorsque celle-ci est absente.
Une version explicitement indiquée reste inchangée. Une référence sans version
dans une feuille n'est pas indexée et provoque un avertissement. Le fichier est
réécrit à chaque compilation et peut être lu avec `csv.DictReader` en Python.

L'index recense les commandes `\exosheet`, `\simplesheet`, `\doublesheet`, `\afoursheet`,
`\exercice`, `\evaluation`, `\evaluationAB` et `\activites` écrites directement
dans le corps des séquences. Il ne parcourt pas les fichiers inclus ni les commandes
construites dynamiquement ou imbriquées dans les arguments d'autres commandes.
Les commentaires LaTeX ne sont pas indexés.

Dans l'onglet Documents, les métadonnées des versions d'exercices et des
activités affichent leurs séquences et utilisations dans `main`. Le filtre
« Présence dans main » conserve les fiches d'exercices ayant au moins une
version correspondante et les activités correspondantes ; seules les versions
correspondantes sont dépliées sous chaque fiche. Une fiche peut donc apparaître
dans les deux filtres si certaines de ses versions sont présentes et d'autres
absentes. Les autres types de documents sont exclus lorsque le filtre est actif.
Pour afficher tous les documents correspondant au filtre, saisir `.*`.

L'index décrit des références, et non la preuve qu'un exercice a été traité
pendant l'année. Les évaluations ne distinguent pas devoir surveillé, devoir
maison ou contrôle. Si `main.tex` est plus récent que l'index, l'assistant
utilise les données de la dernière compilation et signale qu'elles peuvent
être périmées. Si l'index est absent ou invalide, il ne classe pas les
documents : recompiler `main.tex`.

## Génération du glossaire

Depuis la racine du projet, `python -m src.generate_glossary --compile` génère
`glossaire-generated.tex`, puis compile `glossaire.tex` dans le même dossier avec
la recette `latexmk` de VS Code. La sortie de compilation reste visible dans la
console ; `latexmk` et LuaLaTeX doivent être accessibles dans le `PATH`.
Après génération, la définition `\def\maxlevel{...}` dans `glossaire.tex` est
mise à jour avec `--niveau-maximal` ; sans cette option, elle est vidée. Le fichier
doit contenir exactement une telle définition, même sans `--compile`. S'il est
absent, il est créé à partir de `templates/template-glossaire.tex` dans le même
dossier.
Le document LaTeX inclut `glossaire-generated.tex` : si une destination
personnalisée est indiquée, elle doit porter ce nom pour être incluse.

## Journal d'impression

Chaque commande d'impression réussie lancée par `src.impress` ou `src.printer`
ajoute une ligne à `data/logs/impress.log` : date, imprimante, document et
paramètres, séparés par `||`. Le succès correspond au code de retour de
SumatraPDF, et ne garantit pas la sortie physique du document. Pour l'option
`-big`, le journal indique le nom du document d'origine.

## Diagnostics et mises à jour

Dans le menu « Mise à jour », les actions d'indexation des codes et des données
et la vérification de la base affichent leurs messages dans une fenêtre dédiée.
L'opération s'exécute en arrière-plan ; la fenêtre reste ouverte jusqu'à sa fin.
La vérification peut compiler les fichiers LaTeX dont le PDF est absent.

Chaque lancement produit un journal distinct dans `assistant/logs/diagnostics/` ;
son chemin est affiché dans la fenêtre. Les journaux de diagnostic datant de
plus de 90 jours sont supprimés lors d'un nouveau lancement. Une erreur
d'écriture du journal ou de l'opération est signalée dans la fenêtre.