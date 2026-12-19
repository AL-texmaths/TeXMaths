# Système de variables DATA/version

Le code est défini dans data/texmf/tex/latex/packages/texmaths-variables.sty et chargé par thedocument. Les syntaxes ci-dessous sont des macros TeX à délimiteurs ; conserver le point-virgule final.

## Référence et définition

Dans le DATA, une référence telle que \<rectangle; appelle la valeur interne var@rectangle. Dans une version, \>rectangle={...}; définit cette valeur. Les accolades autour de la valeur regroupent du texte ou plusieurs commandes. Le point-virgule termine l'affectation.

Extrait observé dans exercice 0001 :

    DATA : triangle \<S1;, \<S2; et \<S3; ; longueur \<L1;.
    version a : \>S1=\textsf{A}; et \>L1=3,5 cm;

La macro \<...; remplace le nom par sa valeur si elle est définie. Sinon elle affiche le nom en police teletype via main@showvar. C'est un mécanisme visible de repli, pas une preuve d'erreur.

## Formes de repli et conditions

- \*nom; remplace par la variable si elle existe, sinon imprime le nom sans l'habillage teletype.
- \ifVarDefined{nom}{branche définie}{branche non définie} permet de choisir une branche selon l'existence de var@nom.
- \!nom=valeur; est une définition conditionnelle : si incatalogue est vrai, elle agit comme \> ; sinon la définition est consommée sans effet. Exemple observé : le DATA de l'exercice 1008 fournit une image par défaut via \!fig=..., puis les versions c à i définissent fig autrement.
- \nodata est le nom réellement défini dans thedocument.cls. Il bascule isdata et incatalogue à faux et apparaît généralement dans les versions avant les affectations.

## Cycle de lecture

Avec l'option exercice, thedocument relie \enonce{XXXX} à read@enonce@from@exercices. Le lecteur charge exercice-XXXX-data.tex dans un groupe, neutralise son documentclass et remplace document par un groupe local. Le corps du DATA passe alors au moteur normal et les références \<...; voient les valeurs définies par la version.

\startdatakeys et \enddatakeys sont des marqueurs neutres définis par texmaths-metadata. \source{code} mémorise le libellé et consomme l'en-tête jusqu'à \enddatakeys lors de l'inclusion. Les macros de métadonnées de l'en-tête ne constituent donc pas le corps de l'énoncé.

## Variables contenant du code

Les valeurs ne sont pas limitées aux nombres. Dans 0069, une variable segments contient des appels tikzSegment développés dans un tikzpicture. Dans 1008, fig contient un appel \pdf. Dans 0334, les variantes définissent des expressions mathématiques complètes. Cela permet de maintenir un gabarit commun, mais une valeur peut aussi inclure du contenu qui ressemble à une commande ou un environnement LaTeX.

## Catalogue et prudence

Le catalogue distingue les variables référencées dans DATA, celles définies conditionnellement dans DATA, les noms définis par suffixe de version et les références sans définition trouvée dans l'ensemble. Cette dernière liste n'est pas étiquetée comme erreur : \*nom; et les autres replis peuvent être intentionnels, et une analyse statique ne remplace pas l'exécution TeX.
