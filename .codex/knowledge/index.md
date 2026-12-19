# Connaissances TeXMaths

Ce dossier décrit les sources LaTeX observées dans TeXMaths pour rechercher des références et préparer de nouveaux exercices. Il ne contient pas de copie complète des exercices.

L'analyse a parcouru les 1 045 fichiers DATA, les 1 545 fichiers de versions nommés dans data/latex/exercices, les 22 packages texmaths-*.sty et la classe thedocument.cls. Aucune compilation n'a été lancée.

## Parcours de lecture

- [environnement.md](environnement.md) — architecture, classe thedocument et chargement des packages.
- [architecture-exercices.md](architecture-exercices.md) — inventaire, noms des fichiers, structure DATA/version et écarts observés.
- [conventions-latex.md](conventions-latex.md) — organisation, commandes et structures récurrentes observées.
- [gestion-variables.md](gestion-variables.md) — syntaxe et comportements des variables, valeurs conditionnelles et replis.
- [gestion-illustrations.md](gestion-illustrations.md) — commandes de ressources et vérification des appels à pdf.
- [compilation.md](compilation.md) — recette LuaLaTeX/Latexmk fournie, sans exécution.
- [packages/index.md](packages/index.md) — index des 22 packages personnalisés et pages par package.
- [exemples/index.md](exemples/index.md) — références commentées vers des exercices représentatifs.
- [catalogue-exercices.json](catalogue-exercices.json) — index JSON de chaque identifiant, fichiers, métadonnées, commandes, packages, variables, environnements, types et références PDF.

## Comment lire les constats

Les valeurs de motsCles et des autres métadonnées sont recopiées telles qu'elles apparaissent dans les DATA. Les familles techniques sont établies à partir des environnements et commandes présents dans le code. Une référence d'illustration PDF absente est un statut de fichier, pas une conclusion sur la validité de l'exercice. Un PDF compilé de version absent est une situation distincte et ne retire pas la version du catalogue. Les variables sans définition repérée dans une analyse statique peuvent utiliser les replis définis par le package.

Inventaire arrêté au 19 décembre 2026. Pour de nouveaux fichiers, mettre à jour le catalogue et vérifier à nouveau les références d'illustrations. Aucun générateur de ce catalogue n'a été trouvé dans `.codex/knowledge/` ni dans `scripts/` ; la méthode complète de régénération reste à établir.

## Limites du catalogue

Le catalogue est un index statique, non une exécution de TeX. Les commandes et types de contenu d'un exercice regroupent son DATA et toutes ses versions : leur présence ne signifie pas qu'ils figurent dans chaque version. Les packages explicites sont également détaillés par fichier ; la fermeture `effective_package_closure` est une approximation agrégée, pas la liste des packages effectivement chargés lors de la compilation d'une version donnée. Les branches conditionnelles et les dépendances des packages externes peuvent lui échapper.

Les associations de commandes à un fournisseur sont des indices fondés sur des noms déclarés, non une preuve de résolution effective : une commande peut être redéfinie ou porter le même nom ailleurs. La liste des environnements personnalisés n'est pas exhaustive. `document` n'y figure pas : sa redéfinition locale lors de l'inclusion d'un DATA ne fait pas de lui un environnement propre à texmaths-variables. Les métadonnées et les noms de variables extraits doivent être confirmés dans les sources, en particulier en présence de macros ou de constructions imbriquées.

Les 111 appels PDF actifs et l'existence des fichiers correspondants ont été revérifiés dans l'état local ; cela ne vérifie ni le contenu des PDF ni les chemins possibles d'autres commandes graphiques. Cette vérification ne démontre pas la justesse de tous les autres champs du catalogue.

## Informations à préciser pour automatiser la reproduction

- Le dépôt fournit des templates et un script qui choisit le premier identifiant DATA libre, mais le script écrit sans vérifier l'existence des destinations ; la politique de création doit conserver ce contrôle manuel.
- Les consignes actuelles ne disent pas toujours s'il faut créer un nouvel identifiant avec DATA+c ou ajouter une nouvelle version à un identifiant existant.
- Aucune procédure complète d'extraction/export PDF avec Inkscape (recadrage, options d'export et nommage) n'a été trouvée dans les fichiers consultés.
- Les codes de BO et compétences sont présents dans les DATA et les packages spécialisés, mais leur sélection pédagogique nécessite une source de référence ou une règle de validation dédiée.
- La fermeture des dépendances est statique ; aucune compilation n'a confirmé la présence ou la compatibilité des dépendances externes sur une machine donnée.
