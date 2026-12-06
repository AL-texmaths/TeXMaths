# Création d'un générateur de fiches d'exercices de remediation
L'objectif est de créer un script python dans src/ qui sera utilisé
en invite de commande comme cela par exemple (depuis la racine de cet espace de travail) :
```bash
python remediation_sheet.py --exercices competences/6e/remediation_placer_fraction.json --results ../TableauDC/devoirs_surveilles/6EME_G2_DS4.pdf --output data/latex/remediation/remediation_placer_fraction.tex
```
1. --exercices : le chemin vers le fichier json qui contient les exercices à donner à l'élève en fonction de
sa réussite au contrôle dans la compétence.
2. --results : chemin vers le fichier pdf qui résume les résultats par élèves et par compétences (si le format pdf
ne convient pas, dis moi ce qui pourrait être plus simple d'utilisation pour présenter ces résultats)
3. --output : fichier .tex qui sera compilé par l'utilisateur ou automatiquement grâce à l'option --compile selon
les règles du fichier .vscode/settings.json lignes 27-52.  
Le fichier data/latex/remediation/remediation_placer_fraction.tex existe et compile correctement, ce qui te permet
d'avoir un modèle sur le code latex nécessaire à l'utilisation des exercices par id à quatre chiffres. Le fichier
pdf résultant de la compilation du fichier tex doit être présenté de la sorte :
  - à chaque nouvel élève, on change de page
  - pour chaque élève les ids d'exercices sont tous les exercices de la liste du fichier --exercices correspondant
  au niveau d'acquisition obtenu par l'élève pour cette compétence (fichier --results)

As-tu besoin d'autres questions avant de créer le script ?