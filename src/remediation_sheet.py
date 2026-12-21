#!/usr/bin/env python3
"""Génère des fiches de remédiation à partir d'un JSON et d'un classeur ODS."""

import argparse
import difflib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field


ROOT = Path(__file__).resolve().parents[1]
TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
# Correspondance entre les libellés du classeur et les clés du JSON.
LEVELS = {
    "Non acquis": "NA",
    "Fragile": "F",
    "En cours d'acquisition": "ECA",
    "Satisfaisant": "S",
    "Très satisfaisant": "TS",
}


@dataclass
class Student:
    name: str
    results: dict[str, tuple[str, str]] = field(default_factory=dict)


def load_exercises(path: Path) -> dict[str, dict[str, list[str]]]:
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not data:
        raise ValueError("Le JSON doit contenir au moins une compétence.")
    exercises = {}
    for skill, entry in data.items():
        if not isinstance(skill, str) or not skill.strip() or not isinstance(entry, dict):
            raise ValueError("Chaque compétence du JSON doit être un objet nommé.")
        levels = entry.get("id")
        if not isinstance(levels, dict):
            raise ValueError(f"La compétence {skill!r} doit contenir un objet 'id'.")
        for level, ids in levels.items():
            codes = level.split("/")
            if len(codes) != len(set(codes)) or any(code not in LEVELS.values() for code in codes):
                raise ValueError(f"Niveau d'exercices inconnu pour {skill!r} : {level!r}.")
            if not isinstance(ids, list) or not all(
                isinstance(item, str) and re.fullmatch(r"\d{4}-[a-z]", item)
                for item in ids
            ):
                raise ValueError(f"Liste d'identifiants invalide pour {skill!r}, niveau {level}.")
        for label in LEVELS:
            try:
                exercises_for_level(levels, label)
            except ValueError as error:
                raise ValueError(f"Compétence {skill!r} : {error}") from error
        exercises[skill] = levels
    return exercises


def exercises_for_level(levels: dict[str, list[str]], level: str) -> list[str]:
    key = LEVELS[level]
    if key in levels:
        return levels[key]
    groups = [group for group in levels if key in group.split("/")]
    if len(groups) > 1:
        raise ValueError(
            f"Plusieurs regroupements pour le niveau {key!r} : {', '.join(groups)}. "
            f"Ajouter une liste {key!r} ou supprimer le chevauchement."
        )
    return levels[groups[0]] if groups else []


def cell_text(cell: ET.Element) -> str:
    paragraphs = cell.findall(f"{TEXT}p")
    if paragraphs:
        return " ".join("".join(p.itertext()) for p in paragraphs).strip()
    return cell.get(f"{OFFICE}string-value", cell.get(f"{OFFICE}value", "")).strip()


def row_values(row: ET.Element, limit: int = 5) -> list[str]:
    values = []
    for cell in row:
        if cell.tag not in (f"{TABLE}table-cell", f"{TABLE}covered-table-cell"):
            continue
        repeat = int(cell.get(f"{TABLE}number-columns-repeated", "1"))
        values.extend([cell_text(cell)] * min(repeat, limit - len(values)))
        if len(values) >= limit:
            break
    return values + [""] * (limit - len(values))


def load_results(path: Path, skills: list[str]) -> dict[str, Student]:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
    sheets = [
        sheet for sheet in root.iter(f"{TABLE}table")
        if sheet.get(f"{TABLE}name") == "CORRECTION"
    ]
    if len(sheets) != 1:
        raise ValueError("Le classeur doit contenir une feuille CORRECTION.")
    rows = sheets[0].findall(f"{TABLE}table-row")
    if not rows or row_values(rows[0]) != ["ID", "Nom", "Thème", "Compétence", "Niveau"]:
        raise ValueError("En-têtes attendus dans CORRECTION : ID, Nom, Thème, Compétence, Niveau.")

    absent_ids = {
        values[0] for row in rows[1:]
        if (values := row_values(row))[4] == "Absent" and values[0]
    }
    students: dict[str, Student] = {}
    available_skills: set[str] = set()
    row_number = 1
    for row in rows[1:]:
        repeat = int(row.get(f"{TABLE}number-rows-repeated", "1"))
        values = row_values(row)
        if not any(values):
            row_number += repeat
            continue
        if repeat != 1:
            raise ValueError(f"Ligne {row_number} de CORRECTION répétée avec des données.")
        student_id, name, theme, skill, level = values
        if not student_id or not name or not skill:
            raise ValueError(f"Ligne {row_number} de CORRECTION incomplète : ID, nom et compétence requis.")
        student = students.setdefault(student_id, Student(name))
        if student.name != name:
            raise ValueError(f"Noms différents pour l'élève d'ID {student_id!r}.")
        available_skills.add(skill)
        if skill in skills and student_id not in absent_ids:
            if skill in student.results:
                raise ValueError(f"Résultat en double pour {name!r}, compétence {skill!r}.")
            if level not in LEVELS:
                raise ValueError(
                    f"Niveau inconnu ou absent pour {name!r}, compétence {skill!r} : {level!r}. "
                    "Pour ajouter un niveau, compléter LEVELS dans src/remediation_sheet.py."
                )
            student.results[skill] = (theme, level)
        row_number += 1

    if not students:
        raise ValueError("La feuille CORRECTION ne contient aucun élève.")
    missing = [skill for skill in skills if skill not in available_skills]
    if missing:
        details = []
        for skill in missing:
            suggestions = difflib.get_close_matches(skill, sorted(available_skills), n=1, cutoff=0.8)
            suggestion = f" (libellé proche : {suggestions[0]!r})" if suggestions else ""
            details.append(f"{skill!r}{suggestion}")
        raise ValueError("Compétences du JSON absentes de CORRECTION : " + "; ".join(details))
    students = {student_id: student for student_id, student in students.items() if student_id not in absent_ids}
    for student in students.values():
        absent = [skill for skill in skills if skill not in student.results]
        if absent:
            raise ValueError(f"Résultat absent pour {student.name!r} : {', '.join(absent)}.")
    return students


def escape_latex(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
        "$": r"\$", "&": r"\&", "#": r"\#", "_": r"\_",
        "%": r"\%", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def render_latex(
    exercises: dict[str, dict[str, list[str]]],
    students: dict[str, Student],
    double: bool = False,
) -> str:
    exercise_path = (ROOT / "data" / "latex" / "exercices").as_posix() + "/"
    lines = [
        r"\documentclass{article}",
        r"\usepackage[hmargin=30pt,vmargin=50pt]{geometry}",
        r"\usepackage{tabularray}",
        *([r"\usepackage{multicol}"] if double else []),
        r"\PassOptionsToPackage{hypertexnames=false}{hyperref}",
        r"\usepackage{texmaths-main}",
        r"\usepackage[Comic Sans MS]{texmaths-fonts}",
        r"\makeatletter",
        r"\def\path@to@exercices{\detokenize{" + exercise_path + "}}",
        r"\let\enonce\read@enonce",
        r"\let\remediationreadexercice\read@exercice",
        r"\makeatother",
        r"\newbox\remediationbox",
        r"\def\newexercice#1{\def\remediationnumber{#1}}",
        r"\def\readexercice#1{%",
        r"  \par\bigskip",
        r"  \setbox\remediationbox=\vbox{%",
        r"    \hsize=\linewidth",
        r"    \noindent{\Large\textbf{Exercice \remediationnumber:}}\par\vskip10pt",
        r"    \remediationreadexercice{#1}\par",
        r"  }%",
        r"  \ifdim\dimexpr\ht\remediationbox+\dp\remediationbox\relax>\textheight",
        r"    \PackageWarning{remediation}{Exercice #1 plus haut qu'une page : coupure possible}%",
        r"    \unvbox\remediationbox",
        r"  \else",
        r"    \unvbox\remediationbox" if double else r"    \box\remediationbox",
        r"  \fi",
        r"}",
        r"\begin{document}",
    ]
    for index, student in enumerate(students.values()):
        if index:
            lines.append(r"\setcounter{page}{1}")
        selected = {
            skill: exercises_for_level(levels, student.results[skill][1])
            for skill, levels in exercises.items()
        }
        lines.extend([
            r"{\LARGE\textbf{Séance de remédiation}}\par\vskip10pt",
            r"\noindent\textbf{Élève : " + escape_latex(student.name) + r"}\par\vskip10pt",
            r"\begin{tblr}{colspec={Q[c,m]Q[l,m,wd=300pt]*4{Q[c,m]}},hlines,vlines}",
            r"Thème&Compétences&A&B&C&D\\",
        ])
        for skill, ids in selected.items():
            if not ids:
                continue
            theme, _ = student.results[skill]
            lines.append(escape_latex(theme) + "&" + escape_latex(skill) + r"&&&&\\")
        lines.extend([r"\end{tblr}", r"\par\large"])
        number = 0
        seen: set[str] = set()
        for ids in selected.values():
            for exercise_id in ids:
                if exercise_id in seen:
                    continue
                seen.add(exercise_id)
                number += 1
                if double and number == 1:
                    lines.append(r"\begin{multicols}{2}")
                lines.extend([rf"\newexercice{{{number}}}", rf"\readexercice{{{exercise_id}}}"])
        if double and number:
            lines.append(r"\end{multicols}")
        lines.extend([
            r"\clearpage",
            r"\ifodd\value{page}\else",
            r"  \null\thispagestyle{empty}\newpage",
            r"\fi",
        ])
    lines.append(r"\end{document}")
    return "\n".join(lines) + "\n"


def compile_latex(destination: Path) -> None:
    environment = os.environ.copy()
    environment["PROJECT_ROOT"] = str(ROOT)
    subprocess.run(
        [
            "latexmk", "-r", str(ROOT / "data" / "latex" / ".latexmkrc"),
            "-lualatex", "-synctex=1", "-interaction=nonstopmode",
            "-file-line-error", "-shell-escape", "-recorder", destination.name,
        ],
        cwd=destination.parent,
        env=environment,
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exercices", type=Path, required=True, help="Fichier JSON des exercices.")
    parser.add_argument("--results", type=Path, required=True, help="Classeur ODS des résultats.")
    parser.add_argument("--output", type=Path, required=True, help="Fichier LaTeX à générer.")
    parser.add_argument("--compile", action="store_true", help="Compiler le document avec latexmk.")
    parser.add_argument("--double", action="store_true", help="Disposer les exercices sur deux colonnes.")
    args = parser.parse_args()
    try:
        destination = args.output.resolve()
        if destination.suffix.lower() != ".tex":
            raise ValueError("La sortie doit avoir l'extension .tex.")
        if destination in (args.exercices.resolve(), args.results.resolve()):
            raise ValueError("La sortie ne doit pas écraser un fichier d'entrée.")
        exercises = load_exercises(args.exercices)
        exercise_ids = {
            exercise_id
            for levels in exercises.values()
            for ids in levels.values()
            for exercise_id in ids
        }
        for exercise_id in sorted(exercise_ids):
            exercise_file = ROOT / "data" / "latex" / "exercices" / f"exercice-{exercise_id}.tex"
            if not exercise_file.is_file():
                print(f"Avertissement : fichier d'exercice introuvable : {exercise_file}", file=sys.stderr)
        students = load_results(args.results, list(exercises))
        latex = render_latex(exercises, students, double=args.double)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(latex, encoding="utf-8")
        print(f"{len(students)} fiches générées : {destination}", flush=True)
        if args.compile:
            compile_latex(destination)
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
