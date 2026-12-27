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

    @unittest.skipUnless(
        shutil.which("pdftotext") and shutil.which("pdfinfo"),
        "Utilitaires PDF indisponibles",
    )
    def test_unified_sheets_formats_titles_and_index(self):
        source_text = r"""
\documentclass{themain}
\makeatletter
\def\run@python#1{}
\def\readexercice#1{%
    Contenu #1.
    \def\sheetid{#1}\def\longid{0002-c}%
    \ifx\sheetid\longid\newpage Suite du contenu.\fi
}
\makeatother
\begin{document}
\level{6e}
\sequence{Test}\hiddenfalse
\begin{exercices}
    \exosheet[title={Titre A5}]{0001-c}
    \exosheet[title={Titre A4},format=A4]{0002-c}
    \exosheet[format=A4,type=double,title={Double A4}]{0003-c}{0004-c}
    \exosheet{0005-c}
    \afoursheet[title={Ancienne A4}]{0006-c}
    \simplesheet[format=a4,title={Simple A4}]{0007-c}
    \doublesheet[format=A4]{0008-c}{0009-c}
    \simplesheet{0010-c}
\end{exercices}
\endsequence
\sequence{Cache}\hiddentrue
\exosheet[type=double,title={Cache [test], \undefinedtitle}]{0011-c}{0012-c}
\exosheet{0013-c}
\endsequence
\end{document}
"""
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / "fixture.tex"
            source.write_text(source_text, encoding="utf-8")
            rows = self.compile(source, directory)
            self.assertEqual(
                [row["reference"] for row in rows],
                [f"{number:04d}-c" for number in range(1, 14)],
            )
            self.assertTrue(all(row["masquee"] == "1" for row in rows[-3:]))
            self.compile(source, directory)
            pdf = directory / "fixture.pdf"
            text = subprocess.run(
                ["pdftotext", "-layout", str(pdf), "-"],
                check=True, capture_output=True, text=True,
            ).stdout
            pages = [page for page in text.split("\f") if page.strip()]
            self.assertEqual(len(pages), 10)
            self.assertIn("Titre A5", pages[0])
            self.assertIn("Titre A4", pages[1])
            self.assertNotIn("Titre A5", pages[1])
            self.assertIn("Titre A4", pages[2])
            self.assertIn("Suite du contenu", pages[2])
            self.assertIn("Double A4", pages[3])
            self.assertIn("0003-c", pages[3])
            self.assertIn("0004-c", pages[3])
            self.assertIn("0005-c", pages[4])
            self.assertNotIn("Double A4", pages[4])
            self.assertRegex(pages[4], r"Feuille d.*exercice 5")
            self.assertIn("Ancienne A4", pages[5])
            self.assertIn("Simple A4", pages[6])
            self.assertIn("0008-c", pages[7])
            self.assertIn("0009-c", pages[7])
            self.assertIn("0010-c", pages[8])
            info = subprocess.run(
                ["pdfinfo", "-f", "1", "-l", "9", str(pdf)],
                check=True, capture_output=True, text=True,
            ).stdout
            for number in (1, 5, 9):
                self.assertRegex(info, rf"Page\s+{number} size:\s+595\.\d+ x 420\.\d+ pts")
            for number in (2, 3, 4, 6, 7, 8):
                self.assertRegex(info, rf"Page\s+{number} size:\s+595\.\d+ x 841\.\d+ pts")

    def test_invalid_sheet_options_are_errors(self):
        for option in ("format=A3", "type=triple"):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                source = directory / "fixture.tex"
                source.write_text(
                    r"\documentclass{themain}"
                    r"\begin{document}\begin{exercices}"
                    + rf"\exosheet[{option}]{{0001-c}}"
                    + r"\end{exercices}\end{document}",
                    encoding="utf-8",
                )
                env = os.environ.copy()
                env["TEXINPUTS"] = f"{TEXMF}//{os.pathsep}"
                result = subprocess.run(
                    ["lualatex", "-no-shell-escape", "-interaction=nonstopmode",
                     "-halt-on-error", str(source)],
                    cwd=directory, env=env, text=True, capture_output=True, timeout=120,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("LaTeX Error: Key", result.stdout)

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext indisponible")
    def test_evaluation_pagination_after_page_shipout(self):
        source_text = r"""
\documentclass{themain}
\makeatletter
\def\run@python#1{}
\def\readexercice#1{%
    EXERCISE-#1
    \edef\testid{#1}\def\longone{0004-c}\def\longtwo{0005-c}%
    \ifx\testid\longone\rule{0pt}{400pt}\fi
    \ifx\testid\longtwo\rule{0pt}{400pt}\fi
}
\let\originalrun\main@eval@run@lists
\begin{document}
\level{6e}
\sequence{Pagination}\hiddenfalse
\begincoursstyle Cours court.\endcoursstyle
\def\main@eval@run@lists#1{\originalrun{#1}\newpage}
\evaluationAB{bareme=false,multicols=\multicolstrue}{0001-c,0002-c,0003-c}
\let\main@eval@run@lists\originalrun
\evaluation{sujet=C,bareme=false}{0001-c}
\evaluation{sujet=D,bareme=false}{0004-c,0005-c}
\evaluation{sujet=E,bareme=false}{0001-c}
\def\main@eval@run@lists#1{\originalrun{#1}\newpage}
\evaluation{sujet=F,bareme=false}{0001-c}
\endsequence
\end{document}
"""
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / "fixture.tex"
            source.write_text(source_text, encoding="utf-8")
            self.compile(source, directory)
            self.compile(source, directory)
            text = subprocess.run(
                ["pdftotext", "-layout", str(directory / "fixture.pdf"), "-"],
                check=True, capture_output=True, text=True,
            ).stdout
            pages = [page for page in text.split("\f") if page.strip()]
            self.assertEqual(len(pages), 9)
            self.assertRegex(pages[0], r"\b1/2\b")
            self.assertRegex(pages[1], r"\b2/2\b")
            for index in (2, 3, 4, 7, 8):
                self.assertRegex(pages[index], r"\b1/1\b")
            self.assertRegex(pages[5], r"\b1/2\b")
            self.assertRegex(pages[6], r"\b2/2\b")


if __name__ == "__main__":
    unittest.main()
