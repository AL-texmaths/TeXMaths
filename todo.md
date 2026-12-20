1. Trouver un moyen de regrouper les liens pédagogiques :  
[Automatismes aléatoires algèbre sixième](https://lienbordas.fr/740362_050)  
[Application reperage](https://lienbordas.fr/740362_040)  
2. Préparer évaluation 5 DS5
3. **IMPLEMENTER :** modifier le script python de generation des fiches de remediation.
La tache generer fiches remediations doit vérifier l'existence des fichiers .tex
correspondants aux exercices des fichiers data/competences/*.json de remediation
et produire un warning pour chaque fichier tex non existant. Le code est donné dans
le fichier json (par exemple "1016-c") et le script python doit vérifier la présence
de data/latex/exercices/exercice-1016-c.tex. De manière générale, pour chaque code
récupéré (items des listes), il faut vérifier la présence d fichier `data/latex/exercices/exercice-<codeExercice>.tex`.
4. Exercices à reproduire Panoramaths 6e :
- page 59 : 2 4 5 7 9 14 18
- page 77 : 1 2 7 12 14 17 18 20 32 33 34 41 44
- page 88 : 5 8 10 11 12 15 17 21 23 37 42 45 60 65 71
- page 102 : 2 6 11 40 39 42 45 50 51
- page 112 : 1 2 4 6 7 34 32 35 37 40 44
- page 145 : 5 6 24 26 27 36
- page 162 : 29 33 34 36 37
- page 179 : 1 3 5 6 7 8 10(activité) 13 17 11 15 24 16 30 32 36 38
- page 191 : 1 5 7 8 18 23 24 31 30 38 
5. **IMPLEMENTER :** amélioration de l'assistant (assistant.py).
- pour chaque fichier exercice-<*>-data.tex (fichier DATA) potentiellement affichés
dans la liste de l'onglet document du GUI, il existe, dans le même
dossier un ou plusieurs fichiers exercice-<*>-[a-z].tex où [a-z]
désigne une lettre de l'alphabet en minuscule (fichiers VERSIONS).
- je veux que l'utilisateur aie la possibilité d'afficher les fichiers versions
dans la liste. Mais pour ne pas saturer la liste, il faut que les fichiers
VERSIONS ne soient accessibles à l'utilisateur que si le fichier DATA correspondant
est sélectionné.
- visuellement je voyais les choses ainsi : en sélectionnant un exercice de la liste
les versions disponibles apparaissent également dans la liste en grisée. En dessous de
l'item correspondant au fichier DATA. En changeant de fichier DATA les ancienne VERSIONS
disparaissent. Cela doit être fluide et dynamique.
- attention il n'y a pas que des fichiers DATA dans la liste, il peut y avoir d'autre
types de fichiers avec un autre nom et un autre dossier parent. Cela ne doit pas créer de
conflits.
- bien entendu, le processus d'affichage d'un fichier VERSION est identique à celui
d'un fichier quelconque.