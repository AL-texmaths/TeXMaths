import csv
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEXMF = ROOT / "data" / "texmf"

FIXTURE = r"""
\documentclass{themain}
\begin{document}
\renewcommand{\readexercice}[1]{Test.}
\renewcommand{\subfile}[1]{Activité de test.}
\level{6e}
\sequence{Test\ "quote"}\hiddenfalse
\activites{nom-avec-tirets-1, nom-avec-tirets-2}
\begin{exercices}
    \simplesheet[title={Un titre [entre crochets]}]{0001-c, 0002-d}
    \doublesheet{0001-d}{0003-c}
    \afoursheet{0004-c}
    \exercice{0005-c}{}
\end{exercices}
\evaluation{format=DS,consignes={Test {imbriqué}.}}{0001/1,0006-a/2}
\evaluationAB{format=DS}{{0007/1,0008-c/2},{0009/3}}
\endsequence
\sequence{Cache}\hiddentrue
% \simplesheet{9999-c}
% \activites{ignoree-1}
\activites{ecriture_nombres_entiers-1, nom-avec-tirets-1}
\simplesheet{0010-c}
\evaluation{}{0010/1}
\endsequence
\level{5e}
\sequence{Autre}\hiddentrue
\simplesheet{0011-c}
\endsequence
\end{document}
"""


@unittest.skipUnless(shutil.which("lualatex"), "LuaLaTeX non disponible")
class ThemainIndexTests(unittest.TestCase):
    def compile(self, source, directory):
        env = os.environ.copy()
        env["TEXINPUTS"] = f"{TEXMF}//{os.pathsep}"
        result = subprocess.run(
            [
                "lualatex",
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                str(source),
            ],
            cwd=directory,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout[-8000:])
        with (directory / f"{source.stem}-exercices.csv").open(
            encoding="utf-8", newline=""
        ) as stream:
            return list(csv.DictReader(stream))

    def test_sheets_evaluations_and_hidden_sequences(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / "fixture.tex"
            source.write_text(FIXTURE, encoding="utf-8")
            rows = self.compile(source, directory)

            self.assertEqual(
                [(row["reference"], row["utilisation"]) for row in rows],
                [
                    ("nom-avec-tirets-1", "activite"),
                    ("nom-avec-tirets-2", "activite"),
                    ("0001-c", "feuille"),
                    ("0002-d", "feuille"),
                    ("0001-d", "feuille"),
                    ("0003-c", "feuille"),
                    ("0004-c", "feuille"),
                    ("0005-c", "feuille"),
                    ("0001", "evaluation"),
                    ("0006-a", "evaluation"),
                    ("0007", "evaluation"),
                    ("0008-c", "evaluation"),
                    ("0009", "evaluation"),
                    ("ecriture_nombres_entiers-1", "activite"),
                    ("nom-avec-tirets-1", "activite"),
                    ("0010-c", "feuille"),
                    ("0010", "evaluation"),
                    ("0011-c", "feuille"),
                ],
            )
            self.assertEqual(rows[0], {
                "id": "nom-avec-tirets-1",
                "reference": "nom-avec-tirets-1",
                "niveau": "6e",
                "sequence": "1",
                "cle_sequence": 'Test_"quote"',
                "utilisation": "activite",
                "masquee": "0",
                "type": "activite",
            })
            self.assertEqual(rows[2], {
                "id": "0001",
                "reference": "0001-c",
                "niveau": "6e",
                "sequence": "1",
                "cle_sequence": 'Test_"quote"',
                "utilisation": "feuille",
                "masquee": "0",
                "type": "exercice",
            })
            self.assertEqual(rows[-2]["sequence"], "2")
            self.assertEqual(rows[-2]["masquee"], "1")
            self.assertEqual(rows[-1]["niveau"], "5e")
            self.assertEqual(rows[-1]["sequence"], "1")

            source.write_text(
                FIXTURE.replace(r"\simplesheet{0010-c}", ""), encoding="utf-8"
            )
            rewritten = self.compile(source, directory)
            self.assertNotIn("0010-c", [row["reference"] for row in rewritten])

    def test_main_indexes_hidden_and_grouped_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = self.compile(ROOT / "data" / "latex" / "main.tex", Path(tmp))
        self.assertTrue(any(
            row["id"] == "0151"
            and row["niveau"] == "6e"
            and row["cle_sequence"] == "Entiers_naturels"
            and row["utilisation"] == "feuille"
            and row["masquee"] == "1"
            for row in rows
        ))
        self.assertTrue(any(
            row["id"] == "ecriture_nombres_entiers-1"
            and row["type"] == "activite"
            and row["niveau"] == "6e"
            and row["cle_sequence"] == "Entiers_naturels"
            and row["masquee"] == "1"
            for row in rows
        ))
        self.assertTrue(any(
            row["id"] == "0980"
            and row["cle_sequence"] == "Fractions"
            and row["utilisation"] == "evaluation"
            for row in rows
        ))


if __name__ == "__main__":
    unittest.main()
