Ce dépôt git est placé dans :
MiKTeX\texmfs\data\tex\latex\local

## Choix de la police

Avec la classe `themain`, choisir une des options `NewCenturySchoolbook`,
`Comfortaa`, `Verdana` ou `ComicSansMS`, par exemple :

```latex
\documentclass[ComicSansMS]{themain}
```

Avec une autre classe, charger le package après les autres packages de polices :

```latex
\usepackage[ComicSansMS]{texmaths-fonts}
```

Les mêmes quatre options sont disponibles pour le package. Sans option de police,
`themain` conserve son comportement par défaut. `Verdana` et `ComicSansMS`
nécessitent LuaLaTeX ou XeLaTeX ainsi que les polices correspondantes installées.
Le glossaire utilise LuaLaTeX pour sa génération.

## Options d'évaluation

L'option `bareme=false` masque les points des exercices dans une évaluation,
y compris les deux versions générées par `\evaluationAB`. Par défaut, le barème
reste affiché :

```latex
\evaluationAB{bareme=false, duree=50 min}{0647/2,0779/4}
```

Dans le dernier argument, le barème peut être omis ; il vaut alors `0`
(par exemple, `0647` équivaut à `0647/0`).