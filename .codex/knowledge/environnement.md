# Environnement LaTeX

## Organisation observée

- Sources d'exercices : data/latex/exercices/.
- Classes et packages personnalisés : data/texmf/tex/latex/classes/ et data/texmf/tex/latex/packages/.
- Illustrations : data/graphics/ ; les dossiers contiennent 592 PDF, 28 fichiers eps, 227 gif, 43 pic, 2 ps et 11 svg. Le dossier pdf contient 592 fichiers PDF à la racine et un sous-dossier .git.
- Documentation de cette analyse : .codex/knowledge/.

Le dépôt contient 9 fichiers de classe .cls et 28 fichiers de package .sty, dont 22 nommés texmaths-*.sty. Toutes les sources d'exercice analysées utilisent la classe thedocument. Les autres classes inventoriées sont commun.cls, compte-rendu.cls, diapo.cls, dnbqcm.cls, exam.cls, flash.cls, thecours.cls et themain.cls. Seule thedocument.cls a été analysée intégralement pour cette mission.

## Classe thedocument

Source : data/texmf/tex/latex/classes/thedocument.cls.

La classe hérite de article, charge geometry et fancyhdr, puis les packages texmaths-metadata, texmaths-symbols, texmaths-spacing, texmaths-variables, texmaths-path et texmaths-pytools, puis hyperref. Le commentaire du fichier justifie le chargement de hyperref à cet endroit par un effet d'espacement des enumerate dans une minipage.

Options déclarées dans la classe : a4, exercice et activite. Les autres options sont transmises à article.

- exercice : sélectionne une mise en page A5 paysage par défaut ; avec a4, la mise en page devient A4 portrait. Le code règle aussi enonce vers le lecteur DATA, active le catalogue et fixe l'espace de réponse par défaut à squares.
- activite : règle une mise en page A5 portrait avec marges horizontales de 30 pt et marges haut/bas de 20 pt.
- a4 : active le booléen utilisé par la branche de mise en page de l'option exercice.

La classe initialise isdata à vrai. La commande nodata bascule isdata et incatalogue à faux. À la fin du document, si isdata reste vrai, l'option exercice appelle run@python avec src.write_exercice_packages et le nom du document. C'est un effet de compilation observé dans le code ; il n'a pas été déclenché.

## Différence avec themain

themain.cls charge texmaths-main et propose aussi des options de polices. thedocument.cls ne charge pas texmaths-main ; ne supposez donc pas que tous les outils de texmaths-main sont disponibles dans un exercice autonome. Les fichiers d'exercice chargent souvent explicitement dans le DATA un package spécifique tel que texmaths-tikz, tabularray, pstricks ou scratch3.

## Dépendances

Les dépendances directes de thedocument sont celles listées plus haut. La chaîne transitivement observée comprend notamment texmaths-sources via texmaths-metadata ; texmaths-tools, multicol et enumitem via texmaths-variables ; graphicx, adjustbox, svg, pgfkeys et luacode via texmaths-path ; ainsi que les dépendances des symboles et des espaces de réponse.

Le catalogue enregistre, par exercice, les packages explicitement nommés par fichier et une approximation agrégée des dépendances déductibles des RequirePackage locaux. Cette approximation réunit le DATA et toutes les versions : elle ne prouve pas qu'un package est chargé pour chaque version. Les branches conditionnelles et les dépendances des packages externes ne sont pas nécessairement résolues. Les packages externes comme tikz, tabularray, pstricks et scratch3 restent identifiés par leurs noms, sans analyse de leur code externe.

## Sources de référence

- [thedocument.cls](../../data/texmf/tex/latex/classes/thedocument.cls)
- [Index des packages](packages/index.md)
- [Système DATA/version](architecture-exercices.md)
