import contextlib
import io
import runpy
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch

import pypdf

import src.tools


class ImpressLogTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.log = self.root / "logs" / "impress.log"
        self.pdfs = {}
        for name, size in (("first", (595, 842)), ("second", (595, 842)),
                           ("large", (420, 595))):
            path = self.root / f"{name}.pdf"
            writer = pypdf.PdfWriter()
            writer.add_blank_page(width=size[0], height=size[1])
            writer.write(path)
            self.pdfs[name] = path

    def run_impress(self, arguments, results):
        with (
            patch("src.tools.DEFAULT_DATA_LOG_DIR", self.log.parent),
            patch("src.tools.TMP_DIR", self.root),
            patch("src.tools.get_config", return_value={"settings": {"printers": ["a", "b", "printer"]}}),
            patch("src.tools.get_exe", return_value="executable"),
            patch("src.tools.get_cours_file_path", side_effect=lambda name: self.pdfs[name]),
            patch("subprocess.run", side_effect=[
                subprocess.CompletedProcess([], result) for result in results
            ]),
            patch.object(sys, "argv", ["impress", *arguments]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            runpy.run_module("src.impress", run_name="__main__")

    def entries(self):
        return [
            line.split("||")[1:]
            for line in self.log.read_text().splitlines()
            if "||" in line
        ]

    def test_each_success_is_logged_and_existing_entries_are_preserved(self):
        self.log.parent.mkdir()
        self.log.write_text("IMPRESS LOG FILE\nprevious||printer||old||1x\n")
        self.run_impress(["first;2x", "second;3x"], [0, 0])
        self.assertEqual(self.entries(), [
            ["printer", "old", "1x"],
            ["printer", "first", "2x"],
            ["printer", "second", "3x"],
        ])

    def test_later_print_failure_keeps_previous_success(self):
        self.run_impress(["first;1x", "second;1x"], [0, 1])
        self.assertEqual(self.entries(), [["printer", "first", "1x"]])

    def test_failed_big_preparation_does_not_log_the_wrong_file(self):
        self.run_impress(["first;1x", "large-big;2x"], [0, 1])
        self.assertEqual(self.entries(), [["printer", "first", "1x"]])

    def test_later_exception_does_not_lose_previous_success(self):
        with self.assertRaises(KeyError):
            self.run_impress(["first;1x", "missing;1x"], [0])
        self.assertEqual(self.entries(), [["printer", "first", "1x"]])

    def test_concurrent_appends_preserve_all_entries(self):
        with (
            patch("src.tools.DEFAULT_DATA_LOG_DIR", self.log.parent),
            patch("src.tools.get_config", return_value={"settings": {"printers": ["printer"] * 3}}),
            patch("src.tools.get_exe", return_value="executable"),
        ):
            write_log = runpy.run_module("src.impress")["write_impress_datas"]

        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(lambda n: write_log("printer", str(n), "1x"), range(30)))
        self.assertEqual({entry[1] for entry in self.entries()}, {str(n) for n in range(30)})
        self.assertEqual(len(self.entries()), 30)

    def test_interactive_printer_uses_same_column_order(self):
        chapter = self.root / "6e" / "Ch1"
        chapter.mkdir(parents=True)
        (chapter / "6e-Ch1-first.pdf").touch()
        impress = ModuleType("src.impress")
        impress.print_pdf = Mock(return_value=0)
        impress.write_impress_datas = Mock()

        with (
            patch("src.tools.get_config", return_value={"settings": {"printers": ["printer"]}}),
            patch("src.tools.YEAR_DIR", self.root),
            patch("src.tools.get_cours_file_path", return_value=self.pdfs["first"]),
            patch.dict(sys.modules, {"src.impress": impress}),
            patch("builtins.input", side_effect=["0", "6e-Ch1-first", "2x"]),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            runpy.run_module("src.printer", run_name="__main__")
        impress.write_impress_datas.assert_called_once_with("printer", "6e-Ch1-first", "2x")


if __name__ == "__main__":
    unittest.main()
