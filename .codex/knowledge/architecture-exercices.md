# Architecture des exercices

## Inventaire vérifié

- 1 045 identifiants et 1 045 fichiers DATA.
- 1 545 fichiers de versions. Répartition : a 279, b 244, c 915, d 74, e 16, f 7, g 4, h 3, i 2, j 1.
- Les noms source correspondent au motif exercice-XXXX-data.tex ou exercice-XXXX-[a-j].tex. Les identifiants font tous quatre chiffres et la série couvre 0001 à 1045 sans trou.
- Quatre DATA n'ont aucune version : 0134, 0585, 0666 et 0716. Aucun fichier de version sans DATA correspondant.
- Tous les 2 590 fichiers d'exercice déclarent thedocument. Les fichiers auxiliaires de compilation voisins ne font pas partie de cet inventaire source.

## Rôle de DATA et des versions

Le DATA est un document LaTeX autonome. Son en-tête place les champs pédagogiques entre startdatakeys et enddatakeys, puis le corps contient l'énoncé et les emplacements des valeurs variables. En général, il décrit la structure commune : consignes, listes, tableaux ou figures, et appels à des variables.

Une version est aussi un document LaTeX : elle définit les variables avec la syntaxe \>nom=valeur; puis appelle \enonce{XXXX} pour importer exercice-XXXX-data.tex. Ainsi les valeurs peuvent changer tandis que le corps du DATA est réutilisé. Ce modèle est très fréquent, mais pas absolu : un DATA peut contenir des définitions conditionnelles et une variable de version peut porter du contenu de présentation.

1 544 versions appellent \enonce. Une exception observée, exercice-0386-c.tex, n'a ni appel \enonce ni bornes begin/end document. Cette exception est décrite comme telle, sans inférer sa cause.

## Métadonnées dans DATA

- source, BO et cycle sont présents dans les 1 045 DATA. BO vaut 2026 partout ; cycle vaut 4 dans 902 DATA et 3 dans 143.
- competencesDuSocle est présent dans 1 041 DATA.
- objectifsApprentissage est présent dans 1 037 DATA.
- motsCles est présent dans 984 DATA.
- automatismes est présent dans 647 DATA.
- connaissancesRequises et competencesTravaillees sont déclarés dans le package, mais aucun DATA ne les emploie dans ce corpus.
- Les chaînes vides sont conservées comme chaînes vides dans le catalogue.

Les valeurs motsCles les plus fréquentes incluent addition, soustraction, raisonnement ; angles ; dénombrement, collections ; symétrie ; construction géométrique ; fractions ; multiplication ; raisonnement ; divisibilité ; conversions et unités ; calcul littéral ; triangle ; fonctions ; pourcentage et prix. Le catalogue conserve les valeurs brutes, y compris les groupes combinés.

## Versions et disparités

Les suffixes ne forment pas des séries complètes : la disponibilité de a, b, c, etc. varie selon l'identifiant. c est le suffixe le plus fréquent. Quatre DATA n'ont aucune version. Une absence de suffixe intermédiaire ne suffit pas à conclure qu'un fichier manque.

L'existence d'une version est déterminée par son fichier `.tex`, indépendamment d'un éventuel PDF compilé portant le même nom. Au 19 décembre 2026, 1 511 des 1 545 versions n'ont pas de PDF voisin ; leurs sources restent consultables et figurent dans le catalogue. L'absence de PDF n'est pas une erreur et ne doit pas déclencher sa création. Pour un traitement qui nécessite un PDF compilé, ignorer les versions sans PDF et poursuivre avec les autres. Le catalogue ne stocke pas la présence des PDF compilés ; vérifier leur existence au moment de leur utilisation.

39 DATA contiennent au moins une définition conditionnelle via \!nom=valeur;. Le catalogue distingue les noms définis dans DATA, ceux définis par chaque suffixe, et les références sans définition statique trouvée. Cette dernière liste n'est pas qualifiée automatiquement d'erreur, car le package prévoit des rendus de repli.

## Vérification et indexation existantes

Le service `assistant/services/check_database_service.py` vérifie les noms et la structure des sources DATA des types configurés ; il ne vérifie pas les PDF et ne compile pas les sources. `assistant/services/update_data_service.py` indexe les DATA et lit leur code indépendamment de l'existence d'un PDF. Son champ `pdf` est un chemin attendu, pas une preuve de présence. Ces services ne génèrent pas le catalogue technique de ce dossier et ne dressent pas l'inventaire des versions.

Dans la liste de résultats de l'application, lorsqu'aucun aperçu ni PDF compilé n'est présent, l'aperçu précédent est effacé et les métadonnées du DATA restent affichées. Si l'aperçu est absent mais le PDF existe, ce dernier est utilisé. Les actions d'ouverture explicite dans un lecteur externe sont distinctes et peuvent signaler un fichier introuvable.

## Recherche d'un exercice de référence

Chercher par motsCles, objectifsApprentissage, commandes, environnements, contenu TikZ/Scratch/tableau ou références d'illustration dans [catalogue-exercices.json](catalogue-exercices.json). Ouvrir ensuite le DATA et la version retenue pour vérifier la syntaxe exacte : un résumé JSON ne remplace pas la lecture du code.

## Squelette de création repéré

Les templates data/latex/templates/template-exercice-data.tex et template-exercice-c.tex montrent le squelette utilisé par src/make_new_doc.py : un DATA avec champs pédagogiques vides et une version c contenant nodata puis enonce{}. Le script attribue le premier identifiant manquant parmi les DATA, ou le suivant après la série, et écrit un DATA ainsi qu'un fichier c. Il n'effectue pas de contrôle anti-écrasement avant d'écrire. Vérifier les deux chemins de destination avant tout emploi futur pour respecter la règle de préservation des sources.
