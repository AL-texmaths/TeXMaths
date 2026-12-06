import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from src.generate_glossary import generer_latex, main


ROOT = Path(__file__).resolve().parents[1]


class GenerateGlossaryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.source = Path(self.directory.name) / "glossaire.yaml"
        self.destination = Path(self.directory.name) / "generated.tex"
        self.glossaire = self.source.parent / "glossaire.tex"
        self.glossaire.write_bytes(b"avant\r\n\\def\\maxlevel{}\r\napres\n")

    def write_words(self, words):
        self.source.write_text(
            yaml.safe_dump({"mots": words}, allow_unicode=True), encoding="utf-8"
        )

    def generate(self, niveau_maximal=None):
        with contextlib.redirect_stdout(io.StringIO()):
            generer_latex(self.source, self.destination, niveau_maximal=niveau_maximal)
        return self.destination.read_text(encoding="utf-8")

    def test_sorts_and_writes_only_two_arguments_per_line(self):
        self.write_words([
            {"nom": "Évaluer", "niveau": "3e", "definition_ecrite": "Premier\nsecond\n\nDernier\n"},
            {"nom": "Développer", "niveau": "4e", "definition_ecrite": r"Un \textbf{produit}."},
            {"nom": "Encadrer", "niveau": "6e", "definition_ecrite": "Deux bornes."},
        ])
        self.assertEqual(
            self.generate(),
            "\\writeword{Développer}{Un \\textbf{produit}.}%\n"
            "\\writeword{Encadrer}{Deux bornes.}%\n"
            "\\writeword{Évaluer}{Premier second\\par Dernier}%\n",
        )

    def test_filters_by_maximum_level_inclusively(self):
        self.write_words([
            {"nom": niveau, "niveau": niveau, "definition_ecrite": niveau}
            for niveau in ("6e", "5e", "4e", "3e")
        ])
        for maximum, expected in (
            ("6e", ("6e",)),
            ("5e", ("5e", "6e")),
            ("4e", ("4e", "5e", "6e")),
            ("3e", ("3e", "4e", "5e", "6e")),
        ):
            with self.subTest(maximum=maximum):
                self.assertEqual(
                    self.generate(maximum),
                    "".join(f"\\writeword{{{level}}}{{{level}}}%\n" for level in expected),
                )

    def test_invalid_level_is_reported_when_filtering(self):
        self.write_words([{"nom": "Mot", "niveau": "", "definition_ecrite": "Définition."}])
        with self.assertRaisesRegex(ValueError, "Niveau invalide"):
            self.generate("5e")
        with self.assertRaisesRegex(ValueError, "Niveau maximal invalide"):
            self.generate("2e")

    def test_command_line_with_default_destination_and_filter(self):
        self.write_words([
            {"nom": "A", "niveau": "6e", "definition_ecrite": "A"},
            {"nom": "B", "niveau": "5e", "definition_ecrite": "B"},
        ])
        result = subprocess.run(
            [sys.executable, "-m", "src.generate_glossary", "--niveau-maximal", "5e", str(self.source)],
            cwd=ROOT, capture_output=True, check=True,
        )
        self.assertIn(b"2 mots export", result.stdout)
        self.assertEqual(
            (self.source.parent / "glossaire-generated.tex").read_text(encoding="utf-8"),
            "\\writeword{A}{A}%\n\\writeword{B}{B}%\n",
        )
        self.assertEqual(self.glossaire.read_bytes(), b"avant\r\n\\def\\maxlevel{5e}\r\napres\n")

    def test_compile_uses_vscode_recipe_after_generation(self):
        self.write_words([{"nom": "A", "niveau": "5e", "definition_ecrite": "Définition."}])

        def verify_compilation(command, **kwargs):
            self.assertTrue(self.destination.exists())
            self.assertEqual(self.glossaire.read_bytes(), b"avant\r\n\\def\\maxlevel{5e}\r\napres\n")
            self.assertEqual(command, [
                "latexmk", "-r", str(ROOT / "data" / "latex" / ".latexmkrc"),
                "-lualatex", "-synctex=1", "-interaction=nonstopmode",
                "-file-line-error", "-shell-escape", "-recorder", "glossaire.tex",
            ])
            self.assertEqual(kwargs["cwd"], self.destination.parent.resolve())
            self.assertEqual(kwargs["env"]["PROJECT_ROOT"], str(ROOT))
            self.assertTrue(kwargs["check"])
            self.assertNotIn("stdout", kwargs)
            self.assertNotIn("stderr", kwargs)

        with patch.object(sys, "argv", ["generate_glossary", "--compile", "--niveau-maximal", "5e", str(self.source), str(self.destination)]), \
             patch("src.generate_glossary.subprocess.run", side_effect=verify_compilation) as compile_latex:
            main()
        compile_latex.assert_called_once()
        self.assertEqual(self.glossaire.read_bytes(), b"avant\r\n\\def\\maxlevel{5e}\r\napres\n")

    def test_no_maximum_resets_previous_level(self):
        self.write_words([])
        self.glossaire.write_bytes(b"avant\r\n\\def\\maxlevel{5e}\r\napres\n")
        with patch.object(sys, "argv", ["generate_glossary", str(self.source)]):
            main()
        self.assertEqual(self.glossaire.read_bytes(), b"avant\r\n\\def\\maxlevel{}\r\napres\n")

    def test_missing_glossary_is_created_from_local_template_before_compilation(self):
        self.write_words([{"nom": "A", "niveau": "5e", "definition_ecrite": "A"}])
        self.glossaire.unlink()
        template = self.glossaire.parent / "templates" / "template-glossaire.tex"
        template.parent.mkdir()
        template_content = b"modele\r\n\\def\\maxlevel{}\r\nfin\n"
        template.write_bytes(template_content)

        def verify_compilation(command, **kwargs):
            self.assertEqual(self.glossaire.read_bytes(), b"modele\r\n\\def\\maxlevel{5e}\r\nfin\n")

        with patch.object(sys, "argv", ["generate_glossary", "--compile", "--niveau-maximal", "5e", str(self.source)]), \
             patch("src.generate_glossary.subprocess.run", side_effect=verify_compilation) as compile_latex:
            main()
        compile_latex.assert_called_once()
        self.assertEqual(template.read_bytes(), template_content)

    def test_missing_template_is_reported_without_creating_glossary(self):
        self.write_words([])
        self.glossaire.unlink()
        with patch.object(sys, "argv", ["generate_glossary", "--compile", str(self.source)]), \
             patch("src.generate_glossary.subprocess.run") as compile_latex:
            with self.assertRaises(FileNotFoundError):
                main()
        self.assertFalse(self.glossaire.exists())
        compile_latex.assert_not_called()

    def test_missing_or_duplicate_macro_fails_without_compiling(self):
        self.write_words([])
        for content in (b"no macro", b"\\def\\maxlevel{}\n\\def\\maxlevel{5e}\n"):
            with self.subTest(content=content):
                self.glossaire.write_bytes(content)
                with patch.object(sys, "argv", ["generate_glossary", "--compile", str(self.source)]), \
                     patch("src.generate_glossary.subprocess.run") as compile_latex:
                    with self.assertRaisesRegex(ValueError, "exactement une définition"):
                        main()
                compile_latex.assert_not_called()
                self.assertEqual(self.glossaire.read_bytes(), content)

    def test_compile_failure_is_propagated(self):
        self.write_words([{"nom": "A", "definition_ecrite": "A"}])
        with patch.object(sys, "argv", ["generate_glossary", "--compile", str(self.source)]), \
             patch("src.generate_glossary.subprocess.run", side_effect=subprocess.CalledProcessError(1, "latexmk")):
            with self.assertRaises(subprocess.CalledProcessError):
                main()

    def test_generation_failure_does_not_compile(self):
        self.write_words([{"nom": "", "definition_ecrite": "A"}])
        with patch.object(sys, "argv", ["generate_glossary", "--compile", str(self.source)]), \
             patch("src.generate_glossary.subprocess.run") as compile_latex:
            with self.assertRaises(ValueError):
                main()
        compile_latex.assert_not_called()

    def test_destination_does_not_overwrite_source_tex(self):
        self.write_words([])
        target = self.source.parent / "glossaire.tex"
        target.write_text("source inchangée", encoding="utf-8")
        with patch.object(sys, "argv", ["generate_glossary", "--compile", str(self.source), str(target)]), \
             patch("src.generate_glossary.subprocess.run") as compile_latex, \
             contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main()
        compile_latex.assert_not_called()
        self.assertEqual(target.read_text(encoding="utf-8"), "source inchangée")


if __name__ == "__main__":
    unittest.main()
