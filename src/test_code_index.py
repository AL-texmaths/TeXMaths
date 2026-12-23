import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from assistant.utils.textools import compile_latex, update_code_index


@unittest.skipUnless(shutil.which("latexmk") and shutil.which("lualatex"), "LaTeX non disponible")
class CodeIndexTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.tex_file = self.root / "catalogue.tex"
        self.data_file = self.root / "catalogue-data.txt"
        self.tex_file.write_text(
            "\\documentclass{article}\n"
            "\\newwrite\\datafile\n"
            "\\immediate\\openout\\datafile=\\jobname-data.txt\n"
            "\\immediate\\write\\datafile{catalogue|:|code|:|valeur}\n"
            "\\immediate\\closeout\\datafile\n"
            "\\begin{document}Catalogue\\end{document}\n",
            encoding="utf-8",
        )
        result = compile_latex(self.tex_file, logger=lambda _: None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(self.data_file.exists())

    def test_missing_data_is_regenerated_when_pdf_is_up_to_date(self):
        self.data_file.unlink()

        result = update_code_index(self.root, self.root, self.root, logger=lambda _: None)

        self.assertEqual(result, 0)
        self.assertIn("catalogue|:|code|:|valeur", self.data_file.read_text(encoding="utf-8"))
        self.assertIn('"code": "valeur"', (self.root / "code_index.json").read_text(encoding="utf-8"))

    def test_data_older_than_catalogue_package_is_regenerated(self):
        package = self.root / "catalogue.sty"
        package.touch()
        self.data_file.write_text("catalogue|:|code|:|obsolete\n", encoding="utf-8")
        os.utime(self.data_file, (1, 1))
        config = SimpleNamespace(
            catalogues={"test": SimpleNamespace(
                tex_file_name=self.tex_file.name, sty_file_name=package.name
            )},
            executables={},
        )

        result = update_code_index(
            self.root, self.root, self.root, config=config,
            code_index_file_name="code_index.json", logger=lambda _: None,
        )

        self.assertEqual(result, 0)
        self.assertIn("catalogue|:|code|:|valeur", self.data_file.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
