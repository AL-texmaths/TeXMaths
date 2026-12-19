# texmaths-variables

Source : [data/texmf/tex/latex/packages/texmaths-variables.sty](../../../data/texmf/tex/latex/packages/texmaths-variables.sty) (130 lignes).

## Rôle observé

Définit le stockage et la substitution des variables du modèle DATA/version.

## Dépendances et intégration

RequirePackage direct : texmaths-tools, multicol, enumitem.

Options DeclareOption : aucune repérée. Chargé explicitement dans 0 identifiants ; présent dans la fermeture de dépendances de 1045 identifiants. Une inclusion nulle signifie seulement qu aucune source ne le nomme directement.

## Syntaxe essentielle

La définition est \>nom=valeur; et la référence est \<nom;. \*nom; imprime le nom sans repli typographique lorsqu il manque. \!nom=valeur; ne définit la valeur que lorsque incatalogue est vrai. ifVarDefined choisit une branche selon la présence de la variable.

Le package charge texmaths-tools, multicol et enumitem. Avec la classe thedocument, enonce{XXXX} est relié au lecteur du fichier DATA. Pour les détails du cycle de lecture et les exemples réels, consulter [gestion-variables.md](../gestion-variables.md).

## Commandes déclarées au niveau global

Les noms proviennent des déclarations globales et des accessors créés par newunivar ; les aides internes sont incluses lorsque leur définition est globale.

| Nom |
|---|
| \! |
| \* |
| \< |
| \> |
| \@nexitem |
| \define@expr |
| \desactivatedvariable |
| \endexpr |
| \exercices@torepeat |
| \ifVarDefined |
| \main@defined |
| \main@showvar |
| \main@undefined |
| \nextitem |
| \path@from@data |
| \path@from@exercices |
| \read@enonce |
| \read@enonce@from@data |
| \read@enonce@from@exercices |
| \read@exercice |
| \read@exercice@from@data |
| \simpleCalcList |
| \simpleCalcListInline |
| \simpleCalcListInlineSansNumeros |
| \simpleCalcListItemSep |
| \simpleCalcListThreeColumns |
| \simpleCalcListTwoColumns |
| \startexpr |

## Environnements déclarés au niveau global

| Nom |
|---|
| Aucun environnement global défini dans ce fichier. |

## Usages repérés

Commandes personnalisées reconnues : \>, \<, \!, \simpleCalcList, \simpleCalcListTwoColumns, \*, \+, \endexpr, \startexpr, \simpleCalcListInline, \simpleCalcListInlineSansNumeros, \simpleCalcListThreeColumns.

Exemples documentés : [exercice 0001](../exemples/exercice-0001.md), [exercice 0069](../exemples/exercice-0069.md), [exercice 0334](../exemples/exercice-0334.md), [exercice 1008](../exemples/exercice-1008.md).

Consulter l implémentation pour les délimiteurs littéraux et les clés PGF/TikZ. Aucune compilation n a été lancée ; ces pages décrivent les sources.
