import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from src.remediation_sheet import Student, load_exercises, render_latex


class ExerciseSelectionTests(unittest.TestCase):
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
