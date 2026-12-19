# Exercices de référence

Les champs pédagogiques des fiches sont recopiés des métadonnées DATA quand ils existent. Les commandes, packages, environnements, variantes et références aux illustrations sont relevés dans les sources.

- [Exercice 0001 — Variables de base et partage DATA/version](exercice-0001.md) : Le DATA garde les consignes et les emplacements des paramètres ; la version a définit S1, S2, S3, L1 et L2 puis appelle enonce. Exemple compact pour un exercice textuel paramétré.
- [Exercice 0069 — Figure TikZ portée par une variable](exercice-0069.md) : Le DATA définit conditionnellement segments avec des appels tikzSegment et insère cette variable dans un tikzpicture. Les versions a, b et c redéfinissent segments avec des listes différentes.
- [Exercice 0144 — Triangles construits à partir d angles](exercice-0144.md) : Le DATA contient plusieurs tikzpicture et appelle triangleAngles avec des valeurs d angles, de base, d étiquettes et d orientation.
- [Exercice 0165 — Angles paramétrés par clés TikZ](exercice-0165.md) : Le DATA construit trois figures avec Angle[clés] et tkzLabelAngle. Les paramètres visibles sont angle, color, right side len, left side len et angle size.
- [Exercice 0334 — Calculs détaillés et données variables](exercice-0334.md) : Le DATA organise six expressions avec newcalc ; les versions a à f définissent calcul1 à calcul6.
- [Exercice 0563 — Pyramides numériques et génération TikZ](exercice-0563.md) : Le DATA appelle les variables pyramide1 et pyramide2 ; les versions définissent chacune deux appels à PyramideA avec des séries de nombres différentes.
- [Exercice 0700 — Blocs Scratch et tableaux](exercice-0700.md) : Le DATA combine Scratch, TikZ, tabularray et des listes ; il charge explicitement les packages nécessaires.
- [Exercice 0745 — Figures PSTricks](exercice-0745.md) : Le DATA charge pstricks et pst-plot, puis utilise des environnements pspicture.
- [Exercice 1008 — Illustration PDF et remplacement par variante](exercice-1008.md) : Le DATA déclare fig avec la syntaxe conditionnelle !fig et référence un PDF. Les versions c à g utilisent des PDF, tandis que h et i définissent des figures TikZ ; les PDF référencés sont présents au moment de l'audit.
- [Exercice 0327 — Espace de réponse](exercice-0327.md) : Le DATA utilise answerspace{2cm} après une consigne courte.

Le catalogue complet est [catalogue-exercices.json](../catalogue-exercices.json).
