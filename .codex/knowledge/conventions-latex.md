# Conventions LaTeX observées

## Fichiers et structure

Les sources utilisent exercice-XXXX-data.tex pour le commun et exercice-XXXX-a.tex, etc. pour une version. Les suffixes observés sont des minuscules de a à j. Les identifiants font quatre chiffres. Les fichiers DATA déclarent tous thedocument avec l'option exercice. Les versions reprennent habituellement cette classe, écrivent leurs affectations puis appellent \enonce{XXXX}.

Les en-têtes DATA ont le plus souvent source, BO, cycle, compétences, objectifs et mots-clés avant begin document. L'ordre visuel varie légèrement et certains champs restent absents ; le catalogue ne normalise pas leur contenu.

## Partage entre données et présentation

- Placer généralement dans DATA la consigne commune, la structure LaTeX et les références aux valeurs variables.
- Placer généralement dans les versions les valeurs de nombres, textes ou commandes TikZ qui varient.
- Quand une valeur par défaut du DATA sert à une sortie catalogue, \!nom=valeur; est une construction conditionnelle prévue par texmaths-variables.
- Un corps de variable peut contenir du texte, des mathématiques ou des commandes TikZ ; les valeurs ne sont pas limitées aux nombres.

Ce sont des répartitions fréquentes vérifiées dans les sources, pas des règles universelles. Voir [gestion-variables.md](gestion-variables.md).

## Listes, tableaux et mise en page

Les constructions natives enumerate et itemize sont fréquentes. Les exemples utilisent aussi minipage, hbox, multicols et center pour organiser la page. Pour les tableaux, les environnements observés incluent tblr (tabularray), tabularx et tabular. L'exercice 0700 combine tableaux et Scratch ; l'exercice 0028 combine tblr et TikZ.

## Figures et tracés

TikZ est la méthode personnalisée la plus visible : 474 occurrences de begin tikzpicture dans les sources, avec des commandes comme tikzSegment, triangleAngles, Angle, triangleACA/CCC, NumberLine et PyramideA.

PSTricks reste également présent : 223 ouvertures pspicture et 19 pspicture*. Les exercices déclarent les packages dont leurs dessins ont besoin dans leur préambule DATA ou version.

Les blocs Scratch apparaissent dans 151 environnements scratch. Les tracés de fonctions utilisent parfois axis/pgfplots. Les illustrations prélevées sont insérées avec \pdf ; la référence au fichier et son statut sont indexés par appel.

## Commandes utiles par tâche

| Besoin | Commandes/environnements repérés | Références |
|---|---|---|
| Paramétrer un énoncé | \<nom;, \>nom=valeur;, \*nom;, \!nom=valeur; | [variables](gestion-variables.md), exercices 0001/0069/1008 |
| Dessiner des angles, triangles et segments | Angle, AnglexOy, AngleAOB, triangleAngles, triangleACA/CAC/CCC, tikzSegment | [texmaths-tikz](packages/texmaths-tikz.md), 0144/0165/0690 |
| Poser un calcul | newcalc, calcA–calcL, newcalcline | [texmaths-calc](packages/texmaths-calc.md), 0334 |
| Construire un programme de calcul | program | [texmaths-boxes](packages/texmaths-boxes.md), 0087 |
| Insérer un espace de réponse | setanswerspace, answerspace, doted, dotedline | [texmaths-spacing](packages/texmaths-spacing.md), 0327 |
| Insérer une image PDF | \pdf[options]{nom} | [illustrations](gestion-illustrations.md), 0024/1008 |
| Faire un tableau | tblr, tabularx, tabular | exercices 0028/0700 |
| Présenter un algorithme visuel Scratch | environnement scratch | exercice 0700 |

Certaines macros disponibles ne sont pas appelées par les exercices actuels, notamment plusieurs helpers QCM et tableaux de conversion de texmaths-boxes. Les pages de package le signalent sans inventer d'exemple réel.

## Indentation et limites

Le corpus mélange des lignes sans indentation, des espaces et quelques tabulations ; aucune largeur uniforme n'est démontrée. Les exemples lisibles tendent à indenter les environnements imbriqués, mais ce point doit être traité comme une habitude, pas une règle normative. Les conventions stables sont surtout le nommage des fichiers et l'emploi du modèle DATA/version.
