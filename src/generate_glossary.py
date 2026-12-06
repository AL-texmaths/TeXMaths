#!/usr/bin/env python3
"""Génère les commandes LaTeX du glossaire à partir de glossaire.yaml."""

from pathlib import Path
import argparse
import os
import re
import subprocess
import unicodedata

import yaml


NIVEAUX = ("6e", "5e", "4e", "3e")


def cle_alphabetique(nom: str) -> str:
    """Trie sans distinction de casse ni d'accents."""
    normalise = unicodedata.normalize("NFD", nom.casefold())
    return "".join(c for c in normalise if not unicodedata.category(c).startswith("M"))


def sur_une_ligne(texte: str) -> str:
    """Conserve les paragraphes LaTeX tout en supprimant les retours à la ligne."""
    texte = re.sub(r"\n[ \t]*\n+", lambda _: r"\par ", texte.strip())
    return texte.replace("\n", " ")


def generer_latex(
    source: Path, destination: Path, niveau_maximal: str | None = None
) -> None:
    if niveau_maximal is not None and niveau_maximal not in NIVEAUX:
        raise ValueError(f"Niveau maximal invalide : {niveau_maximal!r}.")

    with source.open("r", encoding="utf-8") as fichier:
        donnees = yaml.safe_load(fichier) or {}
    if not isinstance(donnees, dict):
        raise ValueError("Le fichier YAML doit contenir un dictionnaire à la racine.")
    mots = donnees.get("mots")
    if not isinstance(mots, list):
        raise ValueError("Le fichier YAML doit contenir une liste 'mots'.")

    selection = []
    for numero, mot in enumerate(mots, start=1):
        if not isinstance(mot, dict):
            raise ValueError(f"L'entrée n° {numero} n'est pas un dictionnaire.")
        if mot.get("statut") == "hidden":
            continue
        nom = mot.get("nom")
        definition = mot.get("definition_ecrite")
        if not isinstance(nom, str) or not nom.strip():
            raise ValueError(f"L'entrée n° {numero} doit posséder un nom non vide.")
        if not isinstance(definition, str):
            raise ValueError(f"L'entrée n° {numero} doit posséder une définition écrite.")
        if niveau_maximal is not None:
            niveau = mot.get("niveau")
            if niveau not in NIVEAUX:
                raise ValueError(f"Niveau invalide pour l'entrée n° {numero} : {niveau!r}.")
            if NIVEAUX.index(niveau) > NIVEAUX.index(niveau_maximal):
                continue
        pictogramme = mot.get("pictogramme")
        if pictogramme is not None and not isinstance(pictogramme, str):
            raise ValueError(f"Pictogramme invalide pour l'entrée n° {numero}.")
        selection.append((nom, definition, pictogramme))

    selection.sort(key=lambda mot: cle_alphabetique(mot[0]))
    lignes = [
        r"\writeword{"
        + sur_une_ligne(nom)
        + (" " + f"{{\\Large {pictogramme}}}" if pictogramme else "")
        + "}{"
        + sur_une_ligne(definition)
        + "}%"
        for nom, definition, pictogramme in selection
    ]

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(ligne + "\n" for ligne in lignes), encoding="utf-8")
    print(f"{len(selection)} mots exportés dans : {destination}", flush=True)


def mettre_a_jour_niveau(fichier: Path, niveau_maximal: str | None) -> None:
    contenu = fichier.read_bytes().decode("utf-8")
    motif = r"(?m)(^[ \t]*\\def[ \t]*\\maxlevel[ \t]*\{)[^{}\r\n]*(\})"
    contenu_modifie, nombre = re.subn(
        motif, lambda match: match.group(1) + (niveau_maximal or "") + match.group(2),
        contenu,
    )
    if nombre != 1:
        raise ValueError(f"{fichier} doit contenir exactement une définition de \\maxlevel.")
    if contenu_modifie != contenu:
        fichier.write_bytes(contenu_modifie.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(
        description="Génère un fichier LaTeX depuis le glossaire YAML, trié par nom."
    )
    parser.add_argument(
        "source", nargs="?", type=Path, default=Path("data/latex/glossaire.yaml")
    )
    parser.add_argument(
        "destination", nargs="?", type=Path,
        default=None,
        help="Fichier de sortie (par défaut : glossaire-generated.tex à côté de la source).",
    )
    parser.add_argument(
        "--niveau-maximal", choices=NIVEAUX,
        help="Ne garder que ce niveau et les niveaux précédents (ex. 5e : 6e, 5e).",
    )
    parser.add_argument(
        "--compile", action="store_true",
        help="Compiler glossaire.tex dans le dossier du fichier généré avec latexmk.",
    )
    args = parser.parse_args()
    destination = args.destination or args.source.parent / "glossaire-generated.tex"
    glossaire = destination.parent / "glossaire.tex"
    if destination.resolve() == glossaire.resolve():
        parser.error("La destination ne peut pas être glossaire.tex.")
    generer_latex(args.source, destination, args.niveau_maximal)
    if not glossaire.exists():
        modele = glossaire.parent / "templates" / "template-glossaire.tex"
        contenu_modele = modele.read_bytes()
        with glossaire.open("xb") as fichier:
            fichier.write(contenu_modele)
    mettre_a_jour_niveau(glossaire, args.niveau_maximal)
    if args.compile:
        project_root = Path(__file__).resolve().parents[1]
        subprocess.run(
            [
                "latexmk", "-r", str(project_root / "data" / "latex" / ".latexmkrc"),
                "-lualatex", "-synctex=1", "-interaction=nonstopmode",
                "-file-line-error", "-shell-escape", "-recorder", "glossaire.tex",
            ],
            cwd=destination.parent.resolve(),
            env={**os.environ, "PROJECT_ROOT": str(project_root)},
            check=True,
        )


if __name__ == "__main__":
    main()
