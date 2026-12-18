Voici le premier prompt que je te propose de donner à Codex.

Il s'agit de la mission d'analyse et de découverte de ton environnement LaTeX. Pour cette première mission, Codex ne doit pas encore reproduire d'exercice. Il doit apprendre à connaître ton système et construire une documentation qui servira de référence aux futurs travaux.

Je te conseille de lancer Codex en mode agent, à la racine de ton projet VS Code.

Prompt à fournir à Codex

Mission 1 — Analyse de l'environnement LaTeX TeXMaths

Mission : analyse complète de l'environnement LaTeX TeXMaths

1. Contexte du projet

Tu interviens dans un projet LaTeX existant, appelé TeXMaths.

Ce projet contient plus de 1 000 exercices de mathématiques codés en LaTeX.

L'objectif à terme est de créer un assistant spécialisé dans la reproduction fidèle d'exercices provenant de manuels scolaires.

Cet assistant devra être capable de reproduire les exercices en respectant scrupuleusement les conventions, les commandes, les packages et les méthodes de programmation déjà utilisés dans ce projet.

Tu dois donc commencer par comprendre parfaitement l'environnement existant.

Cette mission constitue exclusivement une phase d'analyse et de documentation.

Tu ne dois pas encore reproduire d'exercice.

2. Règles impératives

Respecte les règles suivantes pendant toute cette mission :

- Ne modifie aucun fichier LaTeX existant.
- Ne modifie aucun package.
- Ne modifie aucune classe LaTeX.
- Ne modifie aucun exercice.
- Ne lance aucune compilation massive.
- Ne supprime aucun fichier.
- Ne crée aucun fichier dans les dossiers contenant les exercices ou les packages.
- Tu peux lire et analyser librement tous les fichiers du projet.
- Tu peux créer les fichiers de documentation demandés dans le dossier .codex/knowledge/.

En cas de doute sur une convention, ne fais aucune supposition : indique clairement ce qui reste à vérifier.

Distingue toujours les fonctionnalités réellement observées dans le code des déductions que tu pourrais en tirer.

3. Les sources à analyser

A. Les exercices

Dossier :

./data/latex/exercices/

Ce dossier contient plus de 1 000 exercices.

Pour chaque exercice, on trouve notamment :

- Un fichier exercice-XXXX-data.tex.
- Plusieurs versions possibles : exercice-XXXX-a.tex, exercice-XXXX-b.tex, etc.

Le fichier DATA contient l'énoncé commun et les emplacements des variables.

Les autres fichiers contiennent les définitions des variables et permettent de produire différentes versions de l'exercice.

Exemple de variable dans un fichier DATA :

\<rectangle;

Exemple de définition dans un fichier de version :

\>rectangle={...};

Les fichiers de versions peuvent contenir du texte, des mathématiques, du code TikZ ou des références à des illustrations externes.

Les fichiers existants sont des références à préserver absolument.

B. Les packages LaTeX

Dossier :

./data/texmf/tex/latex/

Les packages personnalisés portent généralement des noms de la forme :

texmaths-*.tex

Tu dois analyser les packages utilisés dans les exercices et comprendre leur fonctionnement.

Il faut notamment identifier :

- Les commandes définies.
- Les environnements définis.
- Les paramètres et options.
- Les dépendances.
- Les interactions entre packages.
- Les conventions d'utilisation.
- Les commandes particulièrement importantes pour la création d'exercices.

Ne te limite pas aux noms des commandes : lis leur implémentation et recherche des exemples concrets d'utilisation dans les exercices.

C. La classe thedocument

Analyse intégralement la classe :

thedocument.cls

Elle constitue un élément central de l'environnement.

Elle charge notamment les packages :

- texmaths-metadata
- texmaths-symbols
- texmaths-spacing
- texmaths-variables
- texmaths-path
- texmaths-pytools

Étudie les options de classe, les environnements, les commandes et les interactions entre ces packages.

D. Les illustrations

Dossier :

./data/graphics/pdf/

Les illustrations sont généralement extraites des documents originaux avec Inkscape, exportées au format PDF puis insérées dans les exercices.

La commande principale est :

\pdf[options]{nom-du-fichier}

Elle est définie dans le package texmaths-path.

Tu dois comprendre son fonctionnement et rechercher ses différentes utilisations dans les exercices.

4. Points techniques à étudier en priorité

A. Le système DATA / versions

Étudie précisément le fonctionnement des fichiers DATA et des fichiers de versions.

Comprends notamment :

- La commande \startdatakeys.
- La commande \enddatakeys.
- La commande \n­odata.
- La commande \enonce.
- Les commandes \<...; et \>...;.
- Le fonctionnement des variables non définies.
- Les variables conditionnelles.
- Les variables contenant du code TikZ.
- Les variables contenant du texte ou des mathématiques.

Analyse les différences entre les fichiers DATA et les différentes versions.

Détermine quelles parties sont généralement placées dans le fichier DATA et quelles parties sont placées dans les fichiers de versions.

B. Les commandes de présentation

Identifie les commandes personnalisées utilisées pour construire les exercices.

Recherche notamment les commandes permettant de :

- Construire des questions.
- Présenter des listes.
- Construire des tableaux.
- Présenter des calculs.
- Organiser les colonnes.
- Afficher des réponses.
- Gérer les espaces de réponse.
- Construire des figures géométriques.
- Insérer des graphiques.

Pour chaque commande importante, donne sa définition, son rôle et au moins un exemple réel d'utilisation lorsque cela est possible.

C. Les conventions de programmation

Analyse les habitudes de programmation observées dans les exercices :

- Organisation du code.
- Indentation.
- Nommage des variables.
- Nommage des fichiers.
- Utilisation de TikZ.
- Utilisation des environnements mathématiques.
- Gestion des espaces.
- Utilisation des packages.
- Gestion des illustrations.

Distingue les conventions réellement systématiques des habitudes simplement fréquentes.

D. La compilation

La compilation habituelle utilise LuaLaTeX avec Latexmk.

La configuration LaTeX Workshop est la suivante :

json

{
    "name": "latexmkrc",
    "command": "latexmk",
    "args": [
        "-lualatex",
        "-synctex=1",
        "-interaction=nonstopmode",
        "-file-line-error",
        "-shell-escape",
        "-recorder",
        "%DOC%"
    ],
    "env": {
        "PROJECT_ROOT": "%WORKSPACE_FOLDER%"
    }
}


Ne lance aucune compilation pendant cette mission.

Documente simplement les informations nécessaires pour comprendre la procédure.

5. Méthode d'analyse demandée

Ne tente pas de lire superficiellement tous les fichiers.

Procède méthodiquement.

Étape 1 : inventaire

Établis un inventaire des fichiers :

- Nombre d'exercices DATA.
- Nombre de versions.
- Répartition des versions.
- Packages disponibles.
- Classes disponibles.
- Organisation des dossiers graphiques.

Identifie les éventuelles incohérences dans les noms de fichiers.

Étape 2 : analyse des packages

Analyse tous les packages texmaths-*.

Pour chacun, identifie :

- Son objectif.
- Ses dépendances.
- Ses commandes.
- Ses environnements.
- Ses paramètres.
- Ses interactions avec les autres packages.
- Ses exemples d'utilisation.

Accorde une attention particulière aux packages effectivement utilisés dans les exercices.

Étape 3 : analyse des exercices

Analyse l'ensemble des fichiers DATA et des versions.

Tu peux utiliser des scripts Python temporaires pour extraire des informations statistiques et rechercher des commandes.

Identifie les structures récurrentes et les familles d'exercices.

Ne te contente pas de compter les commandes : cherche à comprendre les structures LaTeX qui les utilisent.

Sélectionne ensuite des exercices représentatifs permettant d'illustrer les différentes méthodes de construction.

Pour chaque exemple retenu, indique son chemin exact.

Étape 4 : synthèse

Construis une documentation cohérente, précise et exploitable par un futur agent IA.

Évite les descriptions trop générales.

La documentation doit permettre à un autre agent de reproduire un exercice sans devoir recommencer toute l'analyse.

6. Documentation à produire

Crée l'arborescence suivante :

.codex/knowledge/

text

knowledge/
│
├── index.md
├── environnement.md
├── architecture-exercices.md
├── conventions-latex.md
├── gestion-variables.md
├── gestion-illustrations.md
├── compilation.md
│
├── packages/
│   ├── index.md
│   └── ...
│
└── exemples/
    ├── index.md
    └── ...


index.md

Document d'entrée présentant l'ensemble des connaissances disponibles et indiquant où trouver chaque information.

environnement.md

Présentation générale de l'environnement LaTeX et de son architecture.

architecture-exercices.md

Description précise de l'organisation des fichiers DATA et des différentes versions.

conventions-latex.md

Conventions de programmation observées dans les exercices.

gestion-variables.md

Documentation complète du système de variables.

gestion-illustrations.md

Documentation de la gestion des illustrations, de la commande \pdf et des chemins associés.

compilation.md

Description de la procédure de compilation LuaLaTeX / Latexmk.

packages/

Un fichier Markdown par package important.

Documente les packages avec suffisamment de détails pour qu'un futur agent puisse retrouver facilement la commande adaptée à une situation donnée.

exemples/

Conserve des références vers des exercices représentatifs.

Pour chaque exercice sélectionné, indique :

- Son numéro.
- Ses fichiers DATA et versions.
- Les notions mathématiques concernées.
- Les commandes personnalisées utilisées.
- Les packages sollicités.
- Les techniques LaTeX intéressantes.
- Les raisons pour lesquelles cet exercice constitue un bon exemple.

Ne copie pas inutilement le contenu intégral des exercices.

7. Catalogue des exercices

En complément de la documentation, je souhaite disposer d'un catalogue technique de tous les exercices.

Crée :

.codex/knowledge/catalogue-exercices.json

Ce catalogue doit permettre à un futur agent de rechercher des exercices similaires.

Pour chaque exercice, récupère autant que possible :

- Son identifiant.
- Le nom de son fichier DATA.
- Les versions disponibles.
- Les métadonnées pédagogiques.
- Les commandes personnalisées utilisées.
- Les environnements LaTeX utilisés.
- Les packages identifiables.
- Les variables définies.
- Les types de contenu rencontrés : texte, mathématiques, TikZ, illustrations PDF, tableaux, etc.

Ne déduis pas les notions pédagogiques à partir de simples noms de commandes.

Lorsque l'information n'est pas disponible, utilise une valeur vide ou indique qu'elle reste à déterminer.

Le catalogue doit être valide au format JSON.

8. Préparation du futur assistant

Cette documentation sera utilisée par un futur agent de reproduction d'exercices.

Cet agent devra :

1. Recevoir un PDF numérisé ou une capture PNG d'un exercice de manuel.
2. Analyser l'exercice.
3. Rechercher des exercices similaires dans le catalogue.
4. Consulter les exemples LaTeX pertinents.
5. Créer une nouvelle version exercice-XXXX-c.tex.
6. Réutiliser les commandes et packages existants.
7. Extraire les illustrations nécessaires avec Inkscape.
8. Enregistrer les illustrations dans ./data/graphics/pdf/.
9. Respecter les conventions du projet.

Il ne devra jamais modifier les exercices existants ni les packages.

Garde ces objectifs à l'esprit lorsque tu construis la documentation.

9. Compte rendu final

À la fin de la mission, présente un compte rendu comprenant :

1. L'inventaire du projet.
2. Les principaux enseignements sur l'architecture LaTeX.
3. Les commandes personnalisées les plus importantes.
4. Les packages essentiels.
5. Les conventions de programmation identifiées.
6. Les familles d'exercices rencontrées.
7. Les éventuelles incohérences ou zones d'incertitude.
8. Les fichiers de documentation créés.
9. Les informations qui manquent encore pour construire l'agent de reproduction.

Ne prétends pas avoir analysé un fichier si tu ne l'as pas réellement consulté.

Si le volume du projet nécessite plusieurs passages, procède progressivement et indique précisément ce qui a été analysé et ce qui reste à faire.

10. Critère de réussite

La mission sera terminée lorsque la documentation permettra à un autre agent IA de comprendre :

- Comment fonctionne l'environnement LaTeX.
- Comment sont structurés les exercices.
- Comment fonctionne le système DATA / versions.
- Quelles commandes utiliser.
- Quels packages privilégier.
- Comment insérer les illustrations.
- Comment respecter les conventions existantes.
- Quels exercices consulter comme références.

La priorité absolue est la fiabilité de la documentation, pas la vitesse d'exécution.

2. Comment procéder avec Codex

Je te conseille trois précautions :

1. Ouvre le projet à sa racine dans VS Code. Codex doit pouvoir accéder aux dossiers data/, data/texmf/ et aux classes LaTeX.
2. Vérifie que Git est propre avant de commencer. Cela permettra de contrôler précisément les fichiers créés.
3. Autorise la lecture du projet, mais conserve une validation des modifications. La mission ne nécessite aucune compilation ni modification des sources existantes.

3. Ce que nous ferons après cette première mission

Une fois Codex terminé, je voudrais que tu me transmettes son compte rendu ainsi que le contenu de :

- .codex/knowledge/index.md
- .codex/knowledge/architecture-exercices.md
- .codex/knowledge/conventions-latex.md
- .codex/knowledge/gestion-variables.md

Nous pourrons alors concevoir le deuxième prompt : celui qui permettra de créer le véritable agent de reproduction d'exercices mathématiques.

L'objectif sera notamment de lui apprendre à choisir les bons exercices de référence, à reproduire fidèlement les illustrations et à produire un code LaTeX cohérent avec tes habitudes.

Important : je préfère que cette première analyse soit exhaustive et rigoureuse. C'est elle qui déterminera en grande partie la qualité des reproductions futures.