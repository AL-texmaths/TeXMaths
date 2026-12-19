import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from assistant.services.check_database_service import CheckDatabaseService
from assistant.services.update_data_service import UpdateDataService


class CheckDatabaseServiceTests(unittest.TestCase):
    def test_missing_pdf_does_not_compile_or_stop_checking_data_files(self):
        with tempfile.TemporaryDirectory() as directory:
            exercise_dir = Path(directory) / "exercices"
            exercise_dir.mkdir()
            valid = "\\documentclass\n\\startdatakeys\n\\enddatakeys\n\\begin{document}\n\\end{document}\n"
            (exercise_dir / "exercice-0001-data.tex").write_text(valid, encoding="utf-8")
            (exercise_dir / "exercice-0001-c.tex").write_text("version", encoding="utf-8")
            (exercise_dir / "exercice-0002-data.tex").write_text(
                valid.replace("\\end{document}\n", ""), encoding="utf-8"
            )
            doc_type = SimpleNamespace(
                dir_name="exercices",
                name_pattern=r"-(\d{4})-(data|[a-z])\.([A-Za-z_\.]+)$",
            )
            settings = SimpleNamespace(pedago_service=SimpleNamespace(
                pedago_doc_types={"exercice": doc_type},
                string_check_order=[
                    "\\documentclass", "\\startdatakeys", "\\enddatakeys",
                    "\\begin{document}", "\\end{document}",
                ],
                tex_non_optional_keys=[],
            ))
            messages = []
            service = CheckDatabaseService(settings, Path(directory), logger=messages.append)
            with patch("assistant.services.check_database_service.compile_latex", create=True) as compile_latex:
                service.check_database()

            compile_latex.assert_not_called()
            self.assertEqual(service.database_errors, 1)
            self.assertTrue(any("exercice-0002-data.tex" in message for message in messages))
            self.assertFalse(any("Missing pdf" in message for message in messages))

    def test_data_index_reads_tex_without_a_compiled_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            data_file = Path(directory) / "exercice-0001-data.tex"
            source = "\\startdatakeys\n\\enddatakeys\n\\begin{document}\nContenu\n"
            data_file.write_text(source, encoding="utf-8")
            context = SimpleNamespace(
                config=SimpleNamespace(settings=SimpleNamespace(
                    pedago_service=SimpleNamespace(pedago_doc_types={})
                )),
                paths=SimpleNamespace(latex=Path(directory), code_index=Path(directory)),
            )
            service = UpdateDataService(context)

            document = service.get_doc_dict(data_file, "0001", "exercice")

            self.assertEqual(document["enonce"], source)
            self.assertEqual(Path(document["pdf"]), data_file.with_suffix(".pdf"))
            self.assertFalse(Path(document["pdf"]).exists())
            self.assertEqual(service.errors, 0)


if __name__ == "__main__":
    unittest.main()
