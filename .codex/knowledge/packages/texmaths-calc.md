# texmaths-calc

Source : [data/texmf/tex/latex/packages/texmaths-calc.sty](../../../data/texmf/tex/latex/packages/texmaths-calc.sty) (141 lignes).

## Rôle observé

calcA à calcL prennent chacun un patron délimité d'expression et utilisent notamment `\numexpr` pour leurs calculs entiers. `\newcalc` incrémente le compteur global `\calculcount` et affiche une lettre suivie du signe égal ; il ne calcule pas l'expression qui suit. Dans [l'exercice 0334](../../../data/latex/exercices/exercice-0334-data.tex), le DATA remet le compteur à zéro et associe chaque appel à une variable contenant une expression mathématique.

`\newcalcline{calcul1}{calcul2}{espace}` compose une ligne de deux calculs suivie d'un espace vertical ; aucun point-virgule ne termine sa signature. `\twocolscalc` utilise en revanche la syntaxe délimitée `\twocolscalc gauche=valeur,droite=valeur;`. Les patrons de calcA à calcL doivent être vérifiés individuellement dans le source avant réutilisation.

## Dépendances et intégration

RequirePackage direct : aucun.

Options DeclareOption : aucune repérée. Chargé explicitement dans 8 identifiants ; présent dans la fermeture de dépendances de 8 identifiants. Une inclusion nulle signifie seulement qu aucune source ne le nomme directement.

## Commandes déclarées au niveau global

Les noms proviennent des déclarations globales et des accessors créés par newunivar ; les aides internes sont incluses lorsque leur définition est globale.

| Nom |
|---|
| \calcA |
| \calcB |
| \calcC |
| \calcD |
| \calcE |
| \calcF |
| \calcG |
| \calcH |
| \calcI |
| \calcJ |
| \calcK |
| \calcL |
| \newcalc |
| \newcalcline |
| \twocolscalc |

## Environnements déclarés au niveau global

| Nom |
|---|
| Aucun environnement global défini dans ce fichier. |

## Usages repérés

Commandes personnalisées reconnues : \newcalc, \newcalcline.

Exemples documentés : [exercice 0334](../exemples/exercice-0334.md).

Consulter l implémentation pour les délimiteurs littéraux et les clés PGF/TikZ. Aucune compilation n a été lancée ; ces pages décrivent les sources.
