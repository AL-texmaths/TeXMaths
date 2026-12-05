# A list of useful git commands
## Afficher les commits dans lesquels des fichiers ont été supprimés
```bash
git log --all --diff-filter=D --summary
```
## Afficher les chemins des fichiers supprimés
```bash
git log --all --diff-filter=D --name-only --pretty=format:
```
## Restaurer un fichier connaissant le commit
```bash
git restore --source=COMMIT^ -- chemin/du/fichier
```