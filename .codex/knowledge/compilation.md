# Compilation

La configuration fournie utilise latexmk avec LuaLaTeX :

    {
      "name": "latexmkrc",
      "command": "latexmk",
      "args": [
        "-lualatex", "-synctex=1", "-interaction=nonstopmode",
        "-file-line-error", "-shell-escape", "-recorder", "%DOC%"
      ],
      "env": { "PROJECT_ROOT": "%WORKSPACE_FOLDER%" }
    }

Le document est un exercice-XXXX-data.tex ou une version suffixée. Les classes et packages personnalisés se trouvent sous data/texmf/tex/latex ; l'éditeur ou l'environnement TeX doit rendre cet arbre visible au système de recherche TeX.

La configuration passe PROJECT_ROOT, mais le code actuel de texmaths-path calcule de son côté la racine en cherchant */Projects/ dans status.filename, puis teste plusieurs emplacements Python. La variable PROJECT_ROOT n'est pas lue par ce package dans l'implémentation inspectée.

Les options -shell-escape et texmaths-pytools impliquent que certains packages peuvent lancer des commandes Python via Lua os.execute. La classe thedocument peut aussi lancer src.write_exercice_packages à la fin d'un DATA. D'autres packages ouvrent des fichiers jobname-data. Ces effets sont présents dans le code ; aucune commande de compilation n'a été exécutée durant l'analyse.

Aucun résultat de compilation n'a été utilisé pour inférer la validité des sources ou des références.

## Effet de compilation à préserver

La classe thedocument appelle src.write_exercice_packages à la fin de la compilation d'un DATA tant que isdata est vrai. Le script lit les lignes usepackage situées avant startdatakeys, puis réécrit les fichiers de versions du même identifiant : première ligne du DATA, lignes usepackage, nodata, puis contenu antérieur de chaque version après sa première ligne. Une compilation du DATA peut donc modifier les sources de versions existantes. Ce script n'a pas été exécuté pendant cette mission.

## Création d'un nouvel exercice

data/latex/templates/template-exercice-data.tex et template-exercice-c.tex fournissent un squelette DATA et une version c. src/make_new_doc.py choisit le premier trou parmi les identifiants DATA, ou l'identifiant suivant le maximum, puis écrit les deux fichiers dans data/latex/exercices. Le code ne vérifie pas que les deux chemins de destination sont libres avant l'écriture. Dans l'état analysé, la série DATA 0001–1045 est sans trou, donc son calcul conduirait à 1046. Ce comportement est documenté pour orienter le futur agent ; le script n'a pas été exécuté.
