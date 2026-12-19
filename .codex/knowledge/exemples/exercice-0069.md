# Exercice 0069 — Figure TikZ portée par une variable

## Fichiers

- [exercice-0069-data.tex](../../../data/latex/exercices/exercice-0069-data.tex)
- [exercice-0069-a.tex](../../../data/latex/exercices/exercice-0069-a.tex)
- [exercice-0069-b.tex](../../../data/latex/exercices/exercice-0069-b.tex)
- [exercice-0069-c.tex](../../../data/latex/exercices/exercice-0069-c.tex)

## Métadonnées pédagogiques du DATA

- source : 
- BO : 2026
- cycle : 4
- competencesDuSocle : RE
- objectifsApprentissage : C4B1ee,C4B1eg
- motsCles : construction géométrique
- automatismes : C4B1db,C4B1ec

Les notions reprises ici viennent seulement du champ motsCles ; elles ne sont pas déduites des macros.

## Commandes et environnements repérés

Commandes personnalisées reconnues : \!, \<, \>, \BO, \automatismes, \competencesDuSocle, \cycle, \enddatakeys, \enonce, \motsCles, \objectifsApprentissage, \source, \startdatakeys, \tikzSegment.

Environnements observés : center, document, flushleft, tikzpicture.

Packages explicitement chargés dans DATA/versions : texmaths-tikz.

Fermeture de packages déductible de la classe et des RequirePackage locaux : adjustbox, amsmath, amssymb, bbding, dashrule, enumitem, epstopdf-base, etoolbox, eurosym, fancyhdr, fontawesome5, fontenc, fontspec, geometry, graphicx, hyperref, iftex, inputenc, lmodern, luacode, mathrsfs, multicol, pgfkeys, pgfplots, pifont, siunitx, svg, texmaths-colors, texmaths-metadata, texmaths-path, texmaths-pytools, texmaths-sources, texmaths-spacing, texmaths-symbols, texmaths-tikz, texmaths-tools, texmaths-variables, thedocument, tikz, tkz-euclide, xcolor.

## Technique à consulter

Exemple concret de variable contenant du code TikZ et de variantes géométriques qui conservent un énoncé commun.

## Illustrations PDF

Aucune référence à pdf détectée.

## Pourquoi cet exemple est retenu

Le DATA définit conditionnellement segments avec des appels tikzSegment et insère cette variable dans un tikzpicture. Les versions a, b et c redéfinissent segments avec des listes différentes.
