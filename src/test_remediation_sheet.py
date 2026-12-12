import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from src.remediation_sheet import Student, render_latex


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
