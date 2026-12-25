1. Trouver un moyen de regrouper les liens pédagogiques :  
[Automatismes aléatoires algèbre sixième](https://lienbordas.fr/740362_050)  
[Application reperage](https://lienbordas.fr/740362_040)  
4. Exercices à reproduire PNM6E2025 :
- page 59 : *2* *4* *5* *7* *9* *14* *18* (organisation et gestion de données)
- page 77 : *1* *2* *7* *12* *14* *17* *18* *20* *23* *25* *32* *33* *34* *41* *44* (additions et soustraction décimaux)
- page 88 : *5* *8* *10* *11* *12* *15* *17* *21* *23* *37* *42* *45* *60* *65* *71* (multiplications de decimaux, ordre de grandeur)
- page 102 : *1* *2* *6* *11* *40* *39* *42* *45* *50* *51* (divisions décimales)
- page 112 : *1* *2* *4* *6* *7* *34* *33* *32* *35* *37* 
*40* *44* (opérations sur les fractions)
- page 145 : *5* *6* *24* *26* *27* *36* (médiatrice)
- page 162 : *29* *33* *34* *36* *37* (angles et triangles)
- page 179 : *1* *3* *5* *6* *7* *9* *10(activité)* *13* *17* *11* *15* *24* *16* *30* *32* *36* *38* (triangles particuliers)
- page 191 : *1* *5* *7* *8* *16* *18* *22* *23* *24* *31* *30* *38* (somme des angles d'un triangle)

5eme distributivite : PNM6E2025 page 90 : *25* *26* *27* *28* *29* *30* *32* *33* *34*
5eme opérations sur les fraction : *PNM6E2025 page 113*

5. Préparer remediation DS5 5eme
6. Préparer remediation DS6 6eme
7. Préparer le chapitre puissances 5ème
8. Normaliser l'affichage des programmes de calcul.

IMPLEMENTER
1. Generation d'un fichier todo.md à partir des titres de chapitre et des niveaux défini dans les fichier json de progression (data/progressions/). Mon objectifs et de me permettre d'avoir une vision permanente des objectifs atteint concernant la préparation de mes cours.  
Je pensais initialement à un fichier todo.md mais tu peux potentiellement me proposer d'autres types de fichiers qui seraient plus adaptés à mon besoin. L'idée est que la préparation est divisée en sous-tâches, chaque sous tâches étant liée à un chapitre, voilà les sous tâches pour un chapitre (tu peux reformuler pour plus de clarté/concision) :

>PROTOCOLE DE CREATION/MISE A JOUR DE CHAPITRE
>1. Recenser des exercices intéressant dans les manuels (20-30).
>2. Recopier les exercices manquants dans la base
de donnée.
>3. Choisir une petite dizaine d'exercices pour le contrôle.
>4. Remplir le fichier de configuration .yaml du contrôle avec les compétences à évaluer.
>5. Pour chaque sur-competence définie, créer une
fiche d'exercice.
>6. Lister les connaissances nécessaire.
>7. Vérifier la présence des énoncés *.tex.
>8. Écrire le cours qui compile les connaissances et procédures nécessaires.
>8. Pour chaque connaissance/procédure définie dans le cours, choisir une activité d'introduction.


ATTENTION : pour te guider dans ton choix d'une extension de fichier adapté je souhaite que le fichier possède un sytème de hide/show et me permette de noter des symboles correspondant à "En cours" "Réalisé" ou "A faire" au niveau de chaque tâche.
Si toutes les tâches d'un chapitre sont faite, le chapitre sera symbolisé "Réalisé" et hidden.

2. Nouvel onglet qui consiste en une recherche
d'énoncé. Mes énoncés mathématiques sont stockés
dans le dossier data/latex/enonces organisé en
sous-dossier qui contienent des fichier .tex
qui ne sont pas compilable mais destinés à
être inclus dans d'autres fichiers .tex.  
Le nom du sous-dossier correspond au type
d'énoncé.  
Dans le GUI, l'utilisateur doit pouvoir effectuer une recherche regex similaire à celle du deuxième onglet, qui lui montrera les énoncés correspondant à sa recherche. Puisque les fichiers *.tex ne sont pas compilables, il faudrait les afficher avec katex.

