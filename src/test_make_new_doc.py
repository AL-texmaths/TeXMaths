import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import make_new_doc


class MakeNewDocTests(unittest.TestCase):
    def test_named_document_uses_argument_and_increments_identifier(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            templates = root / "templates"
            templates.mkdir()
            (templates / "template-activite.tex").write_text("template", encoding="utf8")
            activites = root / "activites"
            activites.mkdir()
            with patch.object(make_new_doc, "LATEX_DIR", root), \
                    patch.object(make_new_doc, "TEMPLATE_DIR", templates), \
                    patch.object(make_new_doc, "CODE_EXE_PATH", None):
                make_new_doc.main(["activite", "--doc-name=carre_2"])
                make_new_doc.main(["activite", "--doc-name=carre_2"])
            self.assertEqual((activites / "activite-carre_2-1.tex").read_text(encoding="utf8"), "template")
            self.assertEqual((activites / "activite-carre_2-2.tex").read_text(encoding="utf8"), "template")

    def test_missing_or_invalid_name_fails_without_creating_document(self):
        for args in (["activite"], ["flash", "--doc-name="], ["diapo", "--doc-name=../bad"]):
            with self.subTest(args=args), patch.object(make_new_doc, "make_new_and_open") as create:
                with contextlib.redirect_stderr(io.StringIO()) as stderr:
                    with self.assertRaises(SystemExit) as error:
                        make_new_doc.main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertIn("--doc-name", stderr.getvalue())
                create.assert_not_called()

    def test_automatic_types_need_no_name(self):
        with patch.object(make_new_doc, "make_exercice_and_open") as exercise:
            make_new_doc.main(["exercice"])
            exercise.assert_called_once()
        with patch.object(make_new_doc, "make_new_dnbqcm") as qcm, \
                patch.object(make_new_doc, "CODE_EXE_PATH", None):
            qcm.return_value = Path("dnbqcm-0001.tex")
            with contextlib.redirect_stdout(io.StringIO()):
                make_new_doc.main(["dnbqcm", "--doc-name="])
            qcm.assert_called_once()


if __name__ == "__main__":
    unittest.main()
