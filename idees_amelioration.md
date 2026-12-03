# Idées d'amélioration

## Python

### Global

- Vérifier la possibilité d'utiliser nativement Linux pour remplacer SumatraPDF (commande `lp`).
- Vérifier la possibilité de connecter Linux à une imprimante via Wi-Fi.

### Assistant

- API : clarifier le lien entre progression et BO.
  - Une progression peut-elle utiliser des items venant de plusieurs catalogues ?
  - Sinon, ajouter un attribut « catalogue » à chaque progression et empêcher l'ajout d'un item dont le catalogue ne correspond pas.
- Se renseigner sur une manière professionnelle de créer des liens de dépendance verticales entre les items, ainsi qu'une manière de les visualiser.
- Déléguer les responsabilités du script assistant de progression.
- Trouver un moyen de savoir si un exercice a été traité en classe cette année-là.

## Java / HTML

### Exerciseur

- Feedback rapide.
- Indices en cas d'échecs répétés.
- Lien vers la leçon, un exemple, etc.
- Système de niveaux : la réussite de plusieurs exercices d'affilée permet le passage au niveau suivant.
- Le thème VS Code Dark a des tailles de box plus élevées (ancien bug), mais les autres thèmes n'ont pas cette correction.

### Assistant de progression

- Que se passe-t-il si l'on ajoute un item dans le BO ? La progression sauvegardée devient obsolète puisque le code de chaque item change.
- Il faudrait que la progression sauvegardée soit indépendante du code (A1ab, B3ca, etc.) de chaque item.

### Genially

## LaTeX

- Mettre des GIF/animations dans les questions flash ?
- Revoir la macro `\videoManim` de `texmaths-path`.
- Revoir le code avec LuaLaTeX/Expl3 pour l'améliorer.

### Mise à jour de la base de données (fichiers LaTeX)

- Utiliser `\mathpoints` (Maj+MP) et `\currentcolor` (CC).
- Insérer les espaces de réponse dans les exercices.
- Supprimer les overfull/underfull des exercices (voir le log).
- Écrire les métadonnées.

## Pédagogique

- Activité destinée à faire assimiler la notion de surface :
  - Pour calculer l'aire, préparer des petits carreaux en carton. L'élève devra mesurer différentes surfaces à l'aide de ces petits carreaux.
  - Chaque groupe a différents petits carreaux.
  - En classe entière, constater la différence et en détecter la cause.
  - La solution est donc de se mettre d'accord sur une unité d'aire en particulier.
  - Le centimètre carré.
  - Demander s'il existe d'autres unités d'aire connues (cm, dm, ...).
  - Qu'est-ce qui est commun à ces unités ? Réponse : le mètre.
  - Le mètre carré est l'unité de référence. Selon les cas, on choisit différentes unités multiples ou sous-multiples de l'unité de référence.
- Animation qui permet de créer des images mentales pour faciliter la lecture graphique :
  - Problèmes :
    - On connaît l'image, on cherche l'antécédent.
    - On veut l'image de 0 ou l'antécédent de 0.
  - Animation (GIF) qui cache les axes non nécessaires au moment des lectures.
  - Une vidéo Manim serait peut-être plus intéressante.
  - GIF issu des vidéos Manim ?
- Exercice de trigonométrie : démontrer que les angles aigus d'un triangle rectangle isocèle valent 45 degrés avec la tangente.
- Réfléchir à des chapitres centrés sur une action plutôt que sur un thème (« calculer », « représenter les nombres », ...).
- Chaque exercice travaille une compétence. Après correction, l'élève doit s'auto-évaluer. Au moment de réviser, il pourra s'appuyer sur ses autoévaluations.
- Réfléchir a fournir des supports pour les questions flash. Trop de supports à coller font perdre du temps mais on peut imaginer une feuille a4 contenant *tout les supports nécessaires aux question flash* du chapitre, par exemple :
  - tableau de conversion
  - demi-droite graduée
  - 
- Nouvelle modalité pour les questions flash: temps de vérification à la calculatrice
- Dans les questions flash, laisser la question précédente en plus petit
afin de permettre au éléves en retard de quand même répondre.

- Créer un barème pour chaque contrôle, voir pour chaque exercice.
Réfléchir à une manière de noter le barême et de l'intégrer dans le main
comme un document. Ce barème doit être en lien étroit avec les compétences
à développer dans le chapitre concerné.
Le barème doit porter sur des compétences générales : ex.
- L'élève sait mesurer un angle
  - Le rapporteur est bien placé
  - La graduation est correctement lue et choisie
- L'élève sait nommer un angle
- L'élève sait identifier le sommet d'un angle et ses côtés
- ...
- L'élève respecte les règles de réponses aux consignes (répond par des phrases,
justifie si demandé, effectue l'action correcte du verbe de la consigne, l'élève
écrit bien sur le sujet si demandé et sur la copie si non)

- Au moment du rendu de la copie, l'élève doit remplir un tableau d'auto-évaluation
concernant des compétences d'organisation :
  - J'ai utilisé une feuille simple
  - J'ai rempli l'en-tête du sujet avec mon nom, mon prénom et la date
  - J'ai noté mon nom et mon prénom sur ma feuille
  - J'ai laissé de la place à l'enseignant pour un commentaire
  - J'ai écrit un titre sur l'évaluation
Mieux encore, on peut organiser les tableaux par niveau, une fois qu'un niveau est passé,
par exemple deux contrôles de suite avec tout ok, on passe au tableau de niveau 2, etc
- Autre possiblité, ces tableaux sont choisi après la correction du contrôle 1 par
l'enseignant puis donnés avec le contrôle numéro deux pour l'élève. 
- Contrôles nominatifs ?? Par exemple génération automatique puis distribution selon
le plan de classe ?? Paraît difficile à mettre en oeuvre.

s
- Ecrire la correction pour chaque question des exercices puis générer une correction
automatique d'un devoir surveillé.

- pictogrammes : expliquer bulle avec petites lignes
- ordonner: carrés classé par ordre croissant
- traduire: bulle --> symboles mathématiques

- programme scratch pour consolider les expressions littérales :

| langage naturel | programme scratch | expression littérale |
| --- | --- | --- |
Idée pour faciliter la correction. PDF interactif avec cases a cocher qui ressemble a un tableau de compétences. Il y a un tableau par élève (avec système hide and show). En corrigeant,
le professeur coche les différentes compétences. Au préalable il faut attribuer un certain poids a chaque compétence. Une fois que toutes les compétences sont cochées pour chaque élève, les notes totales se calcule pour chaque grand thème de compétence et la note totale se calcul automatiquement.
Prévoir un script python permettant d'exporter ces données dans un fichier csv/ods.
- traduire: bulle --> symboles mathématiques
- bingo avec des nombres écrits différemments (jean-baptiste 6A)

# BUG
- le log impress n'affiche pas la première ligne

pdf général avec des liens internets pour entaînement eval