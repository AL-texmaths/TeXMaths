# texmaths-boxes

Source : [data/texmf/tex/latex/packages/texmaths-boxes.sty](../../../data/texmf/tex/latex/packages/texmaths-boxes.sty) (157 lignes).

## Rôle observé

Charge mdframed, tabularray et texmaths-tools. Interfaces : `\circled[options]{contenu}`, `\colbox[options]{contenu}`, `\program{numéro}{liste}`, `\ConvertTable ht=dimension;`, `\ConvertTableSquare ht=dimension;`, `\ConvertTableCube ht=dimension;`, `\TableauRaisonnement scale=dimension;`. Le point-virgule fait partie des signatures des tableaux délimités, mais pas de celle de `\program`. L'[exercice 0087](../../../data/latex/exercices/exercice-0087-data.tex) utilise `\program` avec des étapes séparées par `\item`. Environnements qcm/qcmquestions, commandes qcmquestion/qcmitem. circled/program sont utilisés ; QCM et conversions ne sont pas trouvés dans les exercices.

## Dépendances et intégration

RequirePackage direct : mdframed, tabularray, texmaths-tools.

Options DeclareOption : aucune repérée. Chargé explicitement dans 20 identifiants ; présent dans la fermeture de dépendances de 20 identifiants. Une inclusion nulle signifie seulement qu aucune source ne le nomme directement.

## Commandes déclarées au niveau global

Les noms proviennent des déclarations globales et des accessors créés par newunivar ; les aides internes sont incluses lorsque leur définition est globale.

| Nom |
|---|
| \ConvertTable |
| \ConvertTableCube |
| \ConvertTableSquare |
| \TableauRaisonnement |
| \carremagique |
| \carremagiqueA |
| \carremagiqueB |
| \circled |
| \colbox |
| \program |
| \programlenght |
| \qcmitem |
| \qcmquestion |
| \set@hideorshow |

## Environnements déclarés au niveau global

| Nom |
|---|
| qcm |
| qcmquestions |

## Usages repérés

Commandes personnalisées reconnues : \circled, \program, \colbox, \programlenght.

Exemple documenté : [exercice 0700](../exemples/exercice-0700.md). Autres sources : [exercice 0019](../../../data/latex/exercices/exercice-0019-data.tex), [exercice 0087](../../../data/latex/exercices/exercice-0087-data.tex).

Consulter l implémentation pour les délimiteurs littéraux et les clés PGF/TikZ. Aucune compilation n a été lancée ; ces pages décrivent les sources.
