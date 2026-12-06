import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from xml.sax.saxutils import escape
from zipfile import ZipFile

from src.remediation_sheet import compile_latex, load_exercises, load_results, render_latex


ROOT = Path(__file__).resolve().parents[1]


def make_ods(path, rows):
    def cell(value):
        return f"<table:table-cell><text:p>{escape(value)}</text:p></table:table-cell>"

    content = (
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
        '<office:body><office:spreadsheet><table:table table:name="CORRECTION">'
        + "".join("<table:table-row>" + "".join(cell(value) for value in row) + "</table:table-row>" for row in rows)
        + '<table:table-row table:number-rows-repeated="1000000">'
        '<table:table-cell table:number-columns-repeated="1000000"/></table:table-row>'
        '</table:table></office:spreadsheet></office:body></office:document-content>'
    )
    with ZipFile(path, "w") as archive:
        archive.writestr("content.xml", content)


class RemediationSheetTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.ods = self.directory / "resultats.ods"
        self.source = self.directory / "exercices.json"
        self.output = self.directory / "fiches.tex"
        self.data = {
            "Compétence 1": {"niveau": "6EME", "id": {
                "NA/F": ["0985-c", "0986-c"], "S": ["0987-c"], "TS": ["0994-c"],
            }},
            "Compétence 2": {"niveau": "6EME", "id": {
                "NA/F": ["0983-c"], "S": ["0988-c"], "TS": ["0984-c"],
            }},
        }
        self.source.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")
        self.header = ["ID", "Nom", "Thème", "Compétence", "Niveau"]
        self.rows = [
            self.header,
            ["1", "Anne & Zoé", "Représenter", "Compétence 1", "Non acquis"],
            ["1", "Anne & Zoé", "Représenter", "Compétence 2", "Satisfaisant"],
            ["2", "Élève 2", "Calculer", "Compétence 1", "Fragile"],
            ["2", "Élève 2", "Calculer", "Compétence 2", "Très satisfaisant"],
        ]
        make_ods(self.ods, self.rows)

    def test_selects_all_exercises_and_starts_each_student_on_a_new_page(self):
        exercises = load_exercises(self.source)
        students = load_results(self.ods, list(exercises))
        latex = render_latex(exercises, students)
        first, second = latex.split(r"\clearpage")
        self.assertIn(r"Anne \& Zoé", first)
        self.assertIn(r"\readexercice{0985-c}", first)
        self.assertIn(r"\readexercice{0986-c}", first)
        self.assertIn(r"\readexercice{0988-c}", first)
        self.assertNotIn(r"\readexercice{0984-c}", first)
        self.assertIn(r"\readexercice{0985-c}", second)
        self.assertIn(r"\readexercice{0984-c}", second)
        self.assertIn(r"\newexercice{1}", second)
        self.assertNotIn(r"\readexercice{0988-c}", second)

    def test_missing_competence_and_student_result_are_errors(self):
        with self.assertRaisesRegex(ValueError, "absentes de CORRECTION"):
            load_results(self.ods, ["Compétence inexistante"])
        make_ods(self.ods, self.rows[:-1])
        with self.assertRaisesRegex(ValueError, "Résultat absent"):
            load_results(self.ods, list(self.data))

    def test_duplicate_and_unknown_results_are_errors(self):
        make_ods(self.ods, self.rows + [self.rows[1]])
        with self.assertRaisesRegex(ValueError, "en double"):
            load_results(self.ods, list(self.data))
        self.rows[1][-1] = ""
        make_ods(self.ods, self.rows)
        with self.assertRaisesRegex(ValueError, "Niveau inconnu ou absent"):
            load_results(self.ods, list(self.data))

    def test_invalid_exercise_id_is_an_error(self):
        self.data["Compétence 1"]["id"]["S"] = ["../autre"]
        self.source.write_text(json.dumps(self.data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "identifiants invalide"):
            load_exercises(self.source)

    def test_command_line_generates_output_and_preserves_it_on_input_error(self):
        command = [
            sys.executable, "-m", "src.remediation_sheet", "--exercices", str(self.source),
            "--results", str(self.ods), "--output", str(self.output),
        ]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        original = self.output.read_text(encoding="utf-8")
        make_ods(self.ods, self.rows[:-1])
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Résultat absent", result.stderr)
        self.assertEqual(self.output.read_text(encoding="utf-8"), original)

    def test_compile_uses_vscode_recipe_in_output_directory(self):
        with patch("src.remediation_sheet.subprocess.run") as run:
            compile_latex(self.output)
        command = run.call_args.args[0]
        self.assertEqual(command, [
            "latexmk", "-r", str(ROOT / "data" / "latex" / ".latexmkrc"),
            "-lualatex", "-synctex=1", "-interaction=nonstopmode",
            "-file-line-error", "-shell-escape", "-recorder", self.output.name,
        ])
        self.assertEqual(run.call_args.kwargs["cwd"], self.output.parent)
        self.assertEqual(run.call_args.kwargs["env"]["PROJECT_ROOT"], str(ROOT))
        self.assertTrue(run.call_args.kwargs["check"])


if __name__ == "__main__":
    unittest.main()
