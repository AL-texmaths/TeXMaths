#!/usr/bin/env bash

# Dossier à traiter (par défaut : dossier courant)
target_dir="${1:-.}"

# Vérifier que le dossier existe
if [[ ! -d "$target_dir" ]]; then
    echo "Erreur : dossier introuvable : $target_dir"
    exit 1
fi

# Se placer dans le dossier contenant les fichiers LaTeX
cd "$target_dir" || exit 1

# Parcourir les fichiers .tex
for f in *.tex; do
    # Vérifier qu'il existe au moins un fichier .tex
    [[ -f "$f" ]] || continue

    pdf="${f%.tex}.pdf"

    if [[ ! -f "$pdf" ]]; then
        echo "Compilation : $f"

        latexmk -lualatex \
            -synctex=1 \
            -interaction=nonstopmode \
            -file-line-error \
            -shell-escape \
            -recorder \
            "$f"
    else
        echo "Ignoré (PDF existant) : $pdf"
    fi
done
