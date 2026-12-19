# Illustrations et chemins

## Deux catégories distinctes

Un PDF compilé d'exercice, par exemple `data/latex/exercices/exercice-0007-c.pdf`, est une sortie éventuelle du fichier de version `.tex` correspondant. Il peut être absent sans que la version soit absente ou inutilisable pour l'analyse du code. Pour une opération nécessitant un tel PDF, ignorer la version qui n'en possède pas et poursuivre les autres ; ne pas créer de PDF pour combler l'absence. Voir [architecture-exercices.md](architecture-exercices.md).

Une illustration PDF est une ressource externe appelée dans le code, notamment par `\pdf`, et recherchée dans `data/graphics/pdf/`. Son statut est indépendant de celui du PDF compilé de l'exercice : une version sans PDF compilé peut référencer une illustration présente, absente ou indéterminée. Les statuts ci-dessous portent uniquement sur ces illustrations.

## Commande pdf

texmaths-path.sty définit \pdf[options]{nom} comme un appel à adjincludegraphics avec le chemin pdf/nom. graphicx infère l'extension PDF lorsque le nom n'en donne pas. Les options sont transmises à adjustbox ; les usages observés comprennent notamment scale et les réglages d'alignement/position compatibles avec adjustbox.

Le package définit aussi les helpers pic, svg, eps et ps ; ils pointent respectivement vers les répertoires pic/, le chemin SVG, eps/ et ps/. graphicspath recherche ../graphics/ et ../../graphics/ relativement aux chemins TeX. Les appels observés suivent data/graphics/pdf pour les illustrations PDF.

Exemples réels : exercice 0024 DATA utilise \pdf[scale=1.15]{pythagore_architecture} ; exercice 1008 DATA utilise \pdf{PNM6E2025-206-21-pic}. Ses versions c à g définissent des références PDF, tandis que h et i fournissent des figures TikZ.

## Audit au 19 décembre 2026

- 592 fichiers PDF sont présents directement sous data/graphics/pdf/.
- 111 appels actifs à \pdf ont été extraits des DATA et versions ; ils concernent 97 identifiants d'exercice.
- Statuts vérifiés : présent 111, absent 0, indéterminé 0. Chaque référence statique de l'état analysé a un fichier correspondant ; aucun PDF absent ni nom dynamique indéterminable n'a été trouvé.

Cette photographie ne transforme pas l'absence future d'un fichier en anomalie. Le catalogue porte un statut par référence : present, missing ou undetermined, le fichier source et la ligne. Les noms contenant une variable ou une expression TeX sont undetermined plutôt que devinés. Les commentaires LaTeX sont écartés. Aucun fichier manquant n'a été créé, téléchargé ou recherché.

Les références aux autres formats sont identifiables par pic, svg, eps, ps, gif et videoManim, mais l'audit de présence demandé porte ici spécifiquement sur \pdf.

## Extraction pour une future reproduction

La procédure de l'[agent de reproduction](../../.github/agents/reproduction-exercices-mathematiques.agent.md) prévoit un découpage autonome : extraction directe des images incorporées lorsque c'est pertinent, découpage vectoriel PDF avec PyMuPDF lorsque possible, ou recadrage d'images avec Pillow. Inkscape reste une option pour les traitements complexes. Avant utilisation de Python, l'agent doit identifier et vérifier l'interpréteur sélectionné dans VS Code, puis utiliser exclusivement celui-ci ; une dépendance absente nécessite l'accord de l'utilisateur avant installation.

L'agent doit vérifier les outils disponibles, repérer la zone, inspecter visuellement le résultat et contrôler format, dimensions, lisibilité, cadrage et chemin avant intégration. Ces étapes décrivent une procédure à suivre, non une extraction ou une compilation déjà effectuée.
