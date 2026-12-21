import json
import io
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src.remediation_sheet import LEVELS, OFFICE, TABLE, TEXT, Student, load_exercises, load_results, main, render_latex


class ResultsTests(unittest.TestCase):
    def load_rows(self, rows, skills):
        root = ET.Element(f"{OFFICE}document-content")
        sheet = ET.SubElement(root, f"{TABLE}table", {f"{TABLE}name": "CORRECTION"})
        for values in [("ID", "Nom", "Thème", "Compétence", "Niveau"), *rows]:
            row = ET.SubElement(sheet, f"{TABLE}table-row")
            for value in values:
                cell = ET.SubElement(row, f"{TABLE}table-cell")
                ET.SubElement(cell, f"{TEXT}p").text = value
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.ods"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("content.xml", ET.tostring(root))
            return load_results(path, skills)

    def test_absent_student_is_skipped_regardless_of_row_order_or_skill(self):
        rows = [
            ("1", "Absent", "Thème", "Skill", "Invalide"),
            ("2", "Présent", "Thème", "Skill", "Fragile"),
            ("1", "Absent", "Thème", "Autre", "Absent"),
            ("3", "Absent aussi", "Thème", "Skill", "Absent"),
        ]
        students = self.load_rows(rows, ["Skill"])
        self.assertEqual(students, {"2": Student("Présent", {"Skill": ("Thème", "Fragile")})})
        rendered = render_latex({"Skill": {"F": ["1021-c"]}}, students)
        self.assertIn("Présent", rendered)
        self.assertNotIn("Absent aussi", rendered)

    def test_all_absent_students_produce_no_sheets(self):
        self.assertEqual(
            self.load_rows([("1", "Alice", "Thème", "Skill", "Absent")], ["Skill"]),
            {},
        )

    def test_in_progress_level_selects_its_exercises_or_none(self):
        students = self.load_rows(
            [("1", "Alice", "Thème", "Skill", "En cours d'acquisition")], ["Skill"]
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exercises.json"
            path.write_text(
                json.dumps({"Skill": {"id": {"NA/F": ["1001-c"], "ECA": ["1002-c"]}}}),
                encoding="utf-8",
            )
            exercises = load_exercises(path)
        rendered = render_latex(exercises, students)
        self.assertIn(r"\readexercice{1002-c}", rendered)
        self.assertNotIn(r"\readexercice{1001-c}", rendered)
        rendered_without_eca = render_latex({"Skill": {"NA/F": ["1001-c"]}}, students)
        self.assertNotIn(r"\readexercice{1001-c}", rendered_without_eca)
        self.assertNotIn("Thème&Skill", rendered_without_eca)

    def test_new_level_can_be_added_to_the_mapping(self):
        with patch.dict(LEVELS, {"Nouveau niveau": "NV"}):
            students = self.load_rows([("1", "Alice", "Theme", "Skill", "Nouveau niveau")], ["Skill"])
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "exercises.json"
                path.write_text(json.dumps({"Skill": {"id": {"NV/ECA": ["1003-c"]}}}), encoding="utf-8")
                exercises = load_exercises(path)
            self.assertIn(r"\readexercice{1003-c}", render_latex(exercises, students))

    def test_invalid_missing_and_duplicate_results_still_raise(self):
        cases = [
            ([("1", "Alice", "Thème", "Skill", "Invalide")], "Niveau inconnu"),
            ([("1", "Alice", "Thème", "Autre", "Fragile"),
              ("2", "Bob", "Thème", "Skill", "Fragile")], "Résultat absent"),
            ([("1", "Alice", "Thème", "Skill", "Fragile"),
              ("1", "Alice", "Thème", "Skill", "Fragile")], "Résultat en double"),
        ]
        for rows, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.load_rows(rows, ["Skill"])


class ExerciseSelectionTests(unittest.TestCase):
    def test_command_warns_once_per_missing_file_across_all_levels(self):
        root = ET.Element(f"{OFFICE}document-content")
        sheet = ET.SubElement(root, f"{TABLE}table", {f"{TABLE}name": "CORRECTION"})
        for values in [
            ("ID", "Nom", "Thème", "Compétence", "Niveau"),
            ("1", "Alice", "Theme", "Skill", "Fragile"),
            ("1", "Alice", "Theme", "Autre", "Fragile"),
        ]:
            row = ET.SubElement(sheet, f"{TABLE}table-row")
            for value in values:
                cell = ET.SubElement(row, f"{TABLE}table-cell")
                ET.SubElement(cell, f"{TEXT}p").text = value
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            exercise_dir = path / "data" / "latex" / "exercices"
            exercise_dir.mkdir(parents=True)
            (exercise_dir / "exercice-1001-c.tex").touch()
            (path / "exercises.json").write_text(json.dumps({
                "Skill": {"id": {"F": ["1001-c", "1002-c"], "S": ["1003-c"]}},
                "Autre": {"id": {"F": ["1002-c"]}},
            }), encoding="utf-8")
            with zipfile.ZipFile(path / "results.ods", "w") as archive:
                archive.writestr("content.xml", ET.tostring(root))
            args = [
                "remediation_sheet", "--exercices", str(path / "exercises.json"),
                "--results", str(path / "results.ods"), "--output", str(path / "sheets.tex"),
            ]
            with patch("src.remediation_sheet.ROOT", path), patch.object(sys, "argv", args):
                stderr = io.StringIO()
                with redirect_stderr(stderr), redirect_stdout(io.StringIO()):
                    self.assertEqual(main(), 0)
                warnings = stderr.getvalue().splitlines()
                self.assertEqual(len(warnings), 2)
                for code in ("1002-c", "1003-c"):
                    self.assertTrue(any(str(exercise_dir / f"exercice-{code}.tex") in w for w in warnings))
                self.assertIn(r"\readexercice{1002-c}", (path / "sheets.tex").read_text(encoding="utf-8"))
                for code in ("1002-c", "1003-c"):
                    (exercise_dir / f"exercice-{code}.tex").touch()
                stderr = io.StringIO()
                with redirect_stderr(stderr), redirect_stdout(io.StringIO()):
                    self.assertEqual(main(), 0)
                self.assertEqual(stderr.getvalue(), "")

    def test_grouped_levels_are_selected_in_any_order_and_specific_levels_take_precedence(self):
        examples = (
            ("ECA/S", ("En cours d'acquisition", "Satisfaisant")),
            ("S/ECA", ("Satisfaisant", "En cours d'acquisition")),
            ("TS/S", ("Très satisfaisant", "Satisfaisant")),
            ("NA/F", ("Non acquis", "Fragile")),
            ("NA/ECA", ("Non acquis", "En cours d'acquisition")),
            ("NA/F/ECA", ("Non acquis", "Fragile", "En cours d'acquisition")),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exercises.json"
            for group, matching in examples:
                with self.subTest(group=group):
                    path.write_text(json.dumps({"Skill": {"id": {group: ["1001-c"]}}}), encoding="utf-8")
                    exercises = load_exercises(path)
                    for level in LEVELS:
                        students = {"1": Student("Alice", {"Skill": ("Theme", level)})}
                        rendered = render_latex(exercises, students)
                        self.assertEqual(r"\readexercice{1001-c}" in rendered, level in matching)

            path.write_text(
                json.dumps({"Skill": {"id": {
                    "ECA/S": ["1001-c"], "S/TS": ["1002-c"], "S": [],
                }}}), encoding="utf-8",
            )
            exercises = load_exercises(path)
            for level, expected in (
                ("En cours d'acquisition", "1001-c"),
                ("Satisfaisant", None),
                ("Très satisfaisant", "1002-c"),
            ):
                rendered = render_latex(
                    exercises, {"1": Student("Alice", {"Skill": ("Theme", level)})}
                )
                for exercise in ("1001-c", "1002-c"):
                    self.assertEqual(rf"\readexercice{{{exercise}}}" in rendered, exercise == expected)

    def test_invalid_or_ambiguous_groups_are_rejected(self):
        invalid_groups = (
            {"ECA/UNKNOWN": []}, {"ECA/": []}, {"/ECA": []}, {"ECA/ECA": []},
            {"ECA /S": []}, {"ECA/S": [], "S/TS": []}, {"ECA/S": [], "S/ECA": []},
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exercises.json"
            for groups in invalid_groups:
                with self.subTest(groups=groups):
                    path.write_text(json.dumps({"Skill": {"id": groups}}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_exercises(path)
            path.write_text(
                json.dumps({"Skill": {"id": {"ECA/S": [], "S/TS": []}}}), encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "Skill.*S.*ECA/S.*S/TS"):
                load_exercises(path)

    def test_double_columns_are_scoped_to_each_nonempty_student_sheet(self):
        exercises = {"Skill": {"NA/F": ["1021-c", "1021-c", "1018-c"], "S": []}}
        students = {
            "1": Student("Alice", {"Skill": ("Theme", "Fragile")}),
            "2": Student("Bob", {"Skill": ("Theme", "Satisfaisant")}),
            "3": Student("Charlie", {"Skill": ("Theme", "Fragile")}),
        }
        single = render_latex(exercises, students)
        self.assertNotIn(r"\usepackage{multicol}", single)
        self.assertNotIn(r"\begin{multicols}", single)

        double = render_latex(exercises, students, double=True)
        self.assertIn(r"\usepackage{multicol}", double)
        sheets = double.split(r"{\LARGE\textbf{Séance de remédiation}}\par\vskip10pt")[1:]
        for sheet in (sheets[0], sheets[2]):
            self.assertLess(sheet.index(r"\end{tblr}"), sheet.index(r"\begin{multicols}{2}"))
            self.assertLess(sheet.index(r"\end{multicols}"), sheet.index(r"\clearpage"))
            self.assertEqual(sheet.count(r"\readexercice{1021-c}"), 1)
            self.assertIn("\\newexercice{1}\n\\readexercice{1021-c}", sheet)
            self.assertIn("\\newexercice{2}\n\\readexercice{1018-c}", sheet)
        self.assertNotIn(r"\begin{multicols}", sheets[1])

    def test_command_line_double_option(self):
        root = ET.Element(f"{OFFICE}document-content")
        sheet = ET.SubElement(root, f"{TABLE}table", {f"{TABLE}name": "CORRECTION"})
        for values in [
            ("ID", "Nom", "Thème", "Compétence", "Niveau"),
            ("1", "Alice", "Theme", "Skill", "Fragile"),
        ]:
            row = ET.SubElement(sheet, f"{TABLE}table-row")
            for value in values:
                cell = ET.SubElement(row, f"{TABLE}table-cell")
                ET.SubElement(cell, f"{TEXT}p").text = value
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "exercises.json").write_text(
                json.dumps({"Skill": {"id": {"F": ["1021-c", "1018-c"]}}}), encoding="utf-8"
            )
            with zipfile.ZipFile(path / "results.ods", "w") as archive:
                archive.writestr("content.xml", ET.tostring(root))
            subprocess.run(
                [sys.executable, "-m", "src.remediation_sheet",
                 "--exercices", str(path / "exercises.json"),
                 "--results", str(path / "results.ods"),
                 "--output", str(path / "sheets.tex"), "--double"],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertIn(r"\begin{multicols}{2}", (path / "sheets.tex").read_text(encoding="utf-8"))

    def test_partial_levels_distinct_levels_and_duplicates(self):
        data = {
            "Partielle": {"id": {"NA/F": ["1021-c"]}},
            "Distincte": {"id": {
                "NA": ["1018-c"], "F": ["0767-c"], "S": ["0649-d"], "TS": ["0649-e"],
            }},
            "Commune": {"id": {
                "NA/F": ["1021-c"], "S": ["0649-d", "1021-d", "1021-d"], "TS": ["1022-c"],
            }},
        }
        levels = ("Non acquis", "Fragile", "Satisfaisant", "Très satisfaisant")
        students = {
            str(index): Student(level, {skill: ("Theme", level) for skill in data})
            for index, level in enumerate(levels)
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exercises.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            exercises = load_exercises(path)
        rendered = render_latex(exercises, students)
        sheets = rendered.split(r"{\LARGE\textbf{Séance de remédiation}}\par\vskip10pt")[1:]
        expected = (
            ["1021-c", "1018-c"],
            ["1021-c", "0767-c"],
            ["0649-d", "1021-d"],
            ["0649-e", "1022-c"],
        )
        for sheet, ids, level in zip(sheets, expected, levels):
            with self.subTest(level=level):
                reads = [line for line in sheet.splitlines() if line.startswith(r"\readexercice{")]
                self.assertEqual(reads, [rf"\readexercice{{{item}}}" for item in ids])
                numbers = [line for line in sheet.splitlines() if line.startswith(r"\newexercice{")]
                self.assertEqual(numbers, [rf"\newexercice{{{i}}}" for i in range(1, len(ids) + 1)])
                self.assertEqual("Theme&Partielle" in sheet, level in levels[:2])
                self.assertIn("Theme&Commune", sheet)

    def test_specific_empty_list_overrides_common_list(self):
        exercises = {"Skill": {"NA/F": ["1021-c"], "NA": []}}
        students = {
            "1": Student("Alice", {"Skill": ("Theme", "Non acquis")}),
            "2": Student("Bob", {"Skill": ("Theme", "Fragile")}),
        }
        sheets = render_latex(exercises, students).split(
            r"{\LARGE\textbf{Séance de remédiation}}\par\vskip10pt"
        )[1:]
        self.assertNotIn(r"\readexercice{1021-c}", sheets[0])
        self.assertNotIn("Theme&Skill", sheets[0])
        self.assertIn(r"\readexercice{1021-c}", sheets[1])

    def test_present_levels_must_be_valid(self):
        invalid_levels = ({"F": ["not-an-id"]}, {"TS": None}, {"TSS": ["1022-c"]})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "exercises.json"
            for levels in invalid_levels:
                with self.subTest(levels=levels):
                    path.write_text(json.dumps({"Skill": {"id": levels}}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_exercises(path)


@unittest.skipUnless(
    shutil.which("pdflatex") and shutil.which("pdftotext"),
    "pdflatex et pdftotext sont nécessaires",
)
class DuplexPaginationTests(unittest.TestCase):
    def test_double_columns_split_long_exercises_and_preserve_duplex(self):
        exercises = {"Skill": {"F": ["0001-a"], "S": []}}
        students = {
            "1": Student("Alice", {"Skill": ("Theme", "Fragile")}),
            "2": Student("Bob", {"Skill": ("Theme", "Satisfaisant")}),
        }
        rendered = render_latex(exercises, students, double=True)
        macros = rendered[rendered.index(r"\newbox\remediationbox"):rendered.index(r"\begin{document}")]
        body = rendered[rendered.index(r"\begin{document}"):]
        body = body.replace(
            r"\begin{tblr}{colspec={Q[c,m]Q[l,m,wd=300pt]*4{Q[c,m]}},hlines,vlines}",
            r"\begin{tabular}{llllll}",
        ).replace(r"\end{tblr}", r"\end{tabular}")
        source = "\n".join([
            r"\documentclass{article}",
            r"\usepackage{multicol}",
            r"\newcount\linecount",
            r"\def\remediationreadexercice#1{%",
            r"  \linecount=0 \loop\advance\linecount by 1",
            r"  \noindent Line\number\linecount\par\vskip 6pt",
            r"  \ifnum\linecount<100 \repeat}",
            macros,
            body,
        ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "sheets.tex").write_text(source, encoding="utf-8")
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "sheets.tex"],
                cwd=path, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            text = subprocess.run(
                ["pdftotext", "-layout", "sheets.pdf", "-"],
                cwd=path, check=True, stdout=subprocess.PIPE,
            ).stdout.decode("utf-8")
        self.assertNotIn(b"Overfull \\vbox", result.stdout)
        self.assertEqual(sorted(map(int, re.findall(r"Line(\d+)", text))), list(range(1, 101)))
        pages = text.split("\f")[:-1]
        self.assertIn("Alice", pages[0])
        bob_page = next(index for index, page in enumerate(pages) if "Bob" in page)
        self.assertGreaterEqual(bob_page, 2)
        self.assertEqual(bob_page % 2, 0)
        self.assertTrue(all("Line" not in page for page in pages[bob_page:]))

    def test_double_columns_render_exercises_side_by_side(self):
        exercises = {"Skill": {"F": ["0001-a", "0002-a"]}}
        students = {"1": Student("Alice", {"Skill": ("Theme", "Fragile")})}
        rendered = render_latex(exercises, students, double=True)
        macros = rendered[rendered.index(r"\newbox\remediationbox"):rendered.index(r"\begin{document}")]
        body = rendered[rendered.index(r"\begin{document}"):]
        body = body.replace(
            r"\begin{tblr}{colspec={Q[c,m]Q[l,m,wd=300pt]*4{Q[c,m]}},hlines,vlines}",
            r"\begin{tabular}{llllll}",
        ).replace(r"\end{tblr}", r"\end{tabular}")
        source = "\n".join([
            r"\documentclass{article}",
            r"\usepackage{multicol}",
            r"\def\remediationreadexercice#1{Exercise content #1}",
            macros,
            body,
        ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "sheets.tex").write_text(source, encoding="utf-8")
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "sheets.tex"],
                cwd=path, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            result = subprocess.run(
                ["pdftotext", "-bbox", "sheets.pdf", "-"],
                cwd=path, check=True, stdout=subprocess.PIPE,
            )
        xml = ET.fromstring(result.stdout)
        ns = {"pdf": "http://www.w3.org/1999/xhtml"}
        headings = [word for word in xml.findall(".//pdf:word", ns) if word.text == "Exercice"]
        self.assertEqual(len(headings), 2)
        self.assertGreater(float(headings[1].get("xMin")), float(headings[0].get("xMin")) + 100)
        self.assertAlmostEqual(float(headings[0].get("yMin")), float(headings[1].get("yMin")), delta=3)

    def test_student_sheets_end_on_even_pages(self):
        exercises = {"Skill": {"NA/F": [], "S": ["0001-a"], "TS": ["0001-a", "0002-a"]}}
        students = {
            "1": Student("Alice", {"Skill": ("Theme", "Non acquis")}),
            "2": Student("Bob", {"Skill": ("Theme", "Satisfaisant")}),
            "3": Student("Charlie", {"Skill": ("Theme", "Très satisfaisant")}),
            "4": Student("Diane", {"Skill": ("Theme", "Non acquis")}),
        }
        cases = [
            (students, 10, ((0, "Alice"), (2, "Bob"), (4, "Charlie"), (8, "Diane")), (1, 7, 9)),
            ({key: students[key] for key in ("1", "2")}, 4, ((0, "Alice"), (2, "Bob")), (1,)),
        ]
        for selected, count, names, blank_pages in cases:
            with self.subTest(students=list(selected)):
                rendered = render_latex(exercises, selected)
                body = rendered[rendered.index(r"\begin{document}"):]
                body = body.replace(
                    r"\begin{tblr}{colspec={Q[c,m]Q[l,m,wd=300pt]*4{Q[c,m]}},hlines,vlines}",
                    r"\begin{tabular}{llllll}",
                ).replace(r"\end{tblr}", r"\end{tabular}")
                source = "\n".join([
                    r"\documentclass{article}",
                    r"\newcommand{\newexercice}[1]{}",
                    r"\newcommand{\readexercice}[1]{\newpage Exercise #1}",
                    body,
                ])

                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory)
                    (path / "sheets.tex").write_text(source, encoding="utf-8")
                    subprocess.run(
                        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "sheets.tex"],
                        cwd=path, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    )
                    result = subprocess.run(
                        ["pdftotext", "-layout", "sheets.pdf", "-"],
                        cwd=path, check=True, stdout=subprocess.PIPE,
                    )

                pages = result.stdout.decode("utf-8").split("\f")
                self.assertEqual(pages.pop(), "")
                self.assertEqual(len(pages), count)
                for index, name in names:
                    self.assertIn(name, pages[index])
                    self.assertTrue(pages[index].strip().endswith("1"))
                for index in blank_pages:
                    self.assertFalse(pages[index].strip())


if __name__ == "__main__":
    unittest.main()
