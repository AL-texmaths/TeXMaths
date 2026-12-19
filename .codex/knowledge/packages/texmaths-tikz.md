# texmaths-tikz

Source : [data/texmf/tex/latex/packages/texmaths-tikz.sty](../../../data/texmf/tex/latex/packages/texmaths-tikz.sty) (751 lignes).

## Rôle observé

Charge tkz-euclide, pgfplots, texmaths-symbols, texmaths-colors et etoolbox ; active plusieurs bibliothèques. Chaque tikzpicture avance la couleur si tizknextcolor vaut vrai. triangleAngles accepte point/base/anglea/angleb/show angles, labels A/B/C et positions ; tikzSegment accepte sommets/lenght/angle/midpos. Angle/AnglexOy/AngleAOB acceptent angle, angle size, color, sommet name/pos/coordx/coordy, right/left side name/pos/len/node pos, below left/right angle et no mark. triangleACA/CAC/CCC prennent options de construction et trois noms entre parenthèses. demidroitegraduee accepte max/subdivisions/echelle. fractionSegmentSurligne prend deux groupes de clés numerateur/denominateur et des options TikZ. Autres : fractions disque/rectangle/segment, funcFromMaths, simpleFunc, NumberLine, PyramideA.

## Dépendances et intégration

RequirePackage direct : tkz-euclide, pgfplots, texmaths-symbols, texmaths-colors, etoolbox.

Options DeclareOption : aucune repérée. Chargé explicitement dans 177 identifiants ; présent dans la fermeture de dépendances de 177 identifiants. Une inclusion nulle signifie seulement qu aucune source ne le nomme directement.

## Commandes déclarées au niveau global

Les noms proviennent des déclarations globales et des accessors créés par newunivar ; les aides internes sont incluses lorsque leur définition est globale.

| Nom |
|---|
| \@true |
| \Angle |
| \AngleAOB |
| \AngleDeFuite |
| \AnglexOy |
| \CoefficientDePerspective |
| \Hauteur |
| \Liste |
| \Longueur |
| \NodeA |
| \NodeD |
| \NumberLine |
| \Profondeur |
| \PyrCol |
| \Pyramide@A |
| \PyramideA |
| \TheNode |
| \brique |
| \circlenum |
| \color@A |
| \color@B |
| \color@C |
| \color@D |
| \demidroitegraduee |
| \diagnum |
| \disque |
| \drawTikzOnPic |
| \encadrer |
| \fraction |
| \fractionDisque |
| \fractionRectangle |
| \fractionSegment |
| \fractionSegmentSurligne |
| \funcFromMaths |
| \hexagone |
| \markscolor |
| \motif |
| \newdownarrow |
| \newuparrow |
| \ptmark |
| \ptmarksize |
| \pyrascale |
| \simpleFunc |
| \the@node |
| \tikzSegment |
| \tikzhelp |
| \triangle@angles |
| \triangleACA |
| \triangleAngles |
| \triangleCAC |
| \triangleCCC |
| \txmt@demidroite@ancienne |
| \txmt@demidroite@options |
| \txmt@triangles@aca |
| \txmt@triangles@cac |
| \txmt@triangles@ccc |

## Environnements déclarés au niveau global

| Nom |
|---|
| Aucun environnement global défini dans ce fichier. |

## Usages repérés

Commandes personnalisées reconnues : \AngleAOB, \AnglexOy, \markscolor, \Angle, \simpleFunc, \demidroitegraduee, \ptmark, \tikzhelp, \tikzSegment, \drawTikzOnPic, \triangleAngles, \NodeA, \NodeD, \NumberLine, \TheNode, \triangleCAC, \triangleACA, \triangleCCC, \motif, \encadrer.

Exemples documentés : [exercice 0069](../exemples/exercice-0069.md), [exercice 0144](../exemples/exercice-0144.md), [exercice 0165](../exemples/exercice-0165.md), [exercice 0563](../exemples/exercice-0563.md). Autre source : [exercice 0690](../../../data/latex/exercices/exercice-0690-data.tex).

Consulter l implémentation pour les délimiteurs littéraux et les clés PGF/TikZ. Aucune compilation n a été lancée ; ces pages décrivent les sources.
