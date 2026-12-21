import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QListWidgetItem

from assistant.controllers.pdf_documents_controller import PdfDocumentsController
from assistant.gui.widgets.results_list import ResultsList
from assistant.models.pedago import PedagoDoc


class ResultsListTests(unittest.TestCase):
    def test_missing_pdf_clears_previous_preview_and_keeps_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            document = SimpleNamespace(
                preview=None, pdf=Path(directory) / "missing.pdf", enonce="source"
            )
            widget = SimpleNamespace(
                pdf_documents_controller=PdfDocumentsController(
                    SimpleNamespace(pedago_data_service=SimpleNamespace(data={"test": document}))
                ),
                pdf_viewer=Mock(),
                metadata_view=Mock(),
            )

            with self.assertLogs("assistant.gui.widgets.results_list", level="INFO") as logs:
                ResultsList.load_pdf(widget, QListWidgetItem("test"))

            widget.pdf_viewer.clear.assert_called_once()
            widget.metadata_view.show_document.assert_called_once_with(document)
            self.assertEqual(widget.current_enonce, "source")
            self.assertIn("Aucun PDF disponible", logs.output[0])

    def test_missing_preview_falls_back_to_available_pdf(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf = Path(directory) / "document.pdf"
            pdf.touch()
            document = SimpleNamespace(
                preview=Path(directory) / "missing-preview.pdf", pdf=pdf, enonce="source"
            )
            widget = SimpleNamespace(
                pdf_documents_controller=PdfDocumentsController(
                    SimpleNamespace(pedago_data_service=SimpleNamespace(data={"test": document}))
                ),
                pdf_viewer=Mock(),
                metadata_view=Mock(),
            )

            ResultsList.load_pdf(widget, QListWidgetItem("test"))

            widget.pdf_viewer.document.load.assert_called_once_with(str(pdf))
            widget.metadata_view.show_document.assert_called_once_with(document)


class ResultsListVersionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name)
        self.exercise_dir = root / "exercices"
        self.exercise_dir.mkdir()
        self.other_dir = root / "autres"
        self.other_dir.mkdir()

        def document(name, directory):
            tex = directory / f"{name}.tex"
            tex.write_text("data", encoding="utf-8")
            return PedagoDoc(
                type="exercice", id=name, tex=tex,
                pdf=tex.with_suffix(".pdf"), enonce="data",
                motsCles="métadonnées",
            )

        self.first = document("exercice-01-data", self.exercise_dir)
        self.second = document("exercice-02-data", self.exercise_dir)
        self.other = document("activite-01", self.other_dir)
        self.documents = {"first": self.first, "second": self.second, "other": self.other}
        self.context = SimpleNamespace(
            pedago_data_service=SimpleNamespace(data=self.documents),
            config=SimpleNamespace(), process_service=Mock(),
        )
        self.controller = PdfDocumentsController(self.context)
        self.viewer = Mock()
        self.metadata = Mock()
        with patch("assistant.gui.widgets.results_list.PdfContextualMenu"):
            self.widget = ResultsList(self.context, self.viewer, self.controller, self.metadata)
        self.addCleanup(self.widget.close)
        for key in self.documents:
            self.widget.addItem(key)

    def add_version(self, name, content="version"):
        path = self.exercise_dir / f"{name}.tex"
        path.write_text(content, encoding="utf-8")
        return path

    def labels(self):
        return [self.widget.item(row).text().strip() for row in range(self.widget.count())]

    def test_versions_follow_selection_and_do_not_conflict_with_other_documents(self):
        self.add_version("exercice-01-b")
        self.add_version("exercice-01-a")
        self.add_version("exercice-01-aa")
        self.add_version("exercice-01-A")
        self.add_version("exercice-02-c")
        (self.other_dir / "exercice-01-c.tex").touch()

        self.widget.setCurrentRow(0)
        self.assertEqual(self.labels(), [
            "first", "exercice-01-a", "exercice-01-b", "second", "other",
        ])
        version_item = self.widget.item(1)
        self.assertTrue(version_item.flags() & Qt.ItemFlag.ItemIsEnabled)
        self.assertEqual(
            version_item.foreground(),
            self.widget.palette().brush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text),
        )
        self.widget.setCurrentRow(1)
        self.assertEqual(self.labels()[1:3], ["exercice-01-a", "exercice-01-b"])
        self.widget.setCurrentItem(self.widget.findItems("second", Qt.MatchExactly)[0])
        self.assertEqual(self.labels(), ["first", "second", "exercice-02-c", "other"])
        self.widget.setCurrentItem(self.widget.findItems("other", Qt.MatchExactly)[0])
        self.assertEqual(self.labels(), ["first", "second", "other"])
        self.assertIs(self.metadata.show_document.call_args.args[0], self.other)
        self.assertEqual(list(self.documents), ["first", "second", "other"])

    def test_version_uses_its_own_tex_pdf_and_parent_metadata(self):
        path = self.add_version("exercice-01-a", "contenu de la version")
        pdf = path.with_suffix(".pdf")
        pdf.touch()
        self.widget.setCurrentRow(0)
        self.widget.setCurrentRow(1)
        item = self.widget.currentItem()
        version = self.metadata.show_document.call_args.args[0]
        self.assertEqual((version.tex, version.pdf, version.enonce), (
            path, pdf, "contenu de la version",
        ))
        self.assertEqual(version.motsCles, self.first.motsCles)
        self.viewer.document.load.assert_called_with(str(pdf))
        self.assertEqual(self.widget.current_enonce, "contenu de la version")
        with patch("assistant.controllers.pdf_documents_controller.resolve_executable", return_value="code"):
            self.controller.open_tex_in_vscode(item)
        self.context.process_service.open_with.assert_called_once_with("code", path)

    def test_rebuilding_results_and_deselecting_remove_versions(self):
        self.add_version("exercice-01-a")
        self.widget.setCurrentRow(0)
        self.widget.clearSelection()
        self.assertEqual(self.labels(), ["first", "second", "other"])
        self.widget.setCurrentRow(0)
        self.assertEqual(self.widget.count(), 4)
        self.widget.clear()
        self.widget.addItem("first")
        self.widget.setCurrentRow(0)
        self.assertEqual(self.labels(), ["first", "exercice-01-a"])

    def test_version_read_error_is_reported(self):
        path = self.add_version("exercice-01-a")
        self.widget.setCurrentRow(0)
        path.unlink()
        with patch("assistant.controllers.pdf_documents_controller.QMessageBox.warning") as warning:
            with self.assertLogs("assistant.controllers.pdf_documents_controller", level="ERROR"):
                self.widget.setCurrentRow(1)
        warning.assert_called_once()
        self.viewer.clear.assert_called()

    def test_keyboard_navigation_keeps_versions_until_another_document(self):
        self.add_version("exercice-01-a")
        self.add_version("exercice-02-b")
        self.widget.setCurrentRow(0)
        QTest.keyClick(self.widget, Qt.Key.Key_Down)
        self.assertEqual(self.widget.currentItem().text().strip(), "exercice-01-a")
        QTest.keyClick(self.widget, Qt.Key.Key_Down)
        self.assertEqual(self.widget.currentItem().text(), "second")
        self.assertEqual(self.labels(), ["first", "second", "exercice-02-b", "other"])
        QTest.keyClick(self.widget, Qt.Key.Key_Down)
        self.assertEqual(self.widget.currentItem().text().strip(), "exercice-02-b")

    def test_missing_version_pdf_is_reported_by_context_action(self):
        self.add_version("exercice-01-a")
        self.first.preview = self.exercise_dir / "parent-preview.pdf"
        self.first.preview.touch()
        self.widget.setCurrentRow(0)
        self.viewer.reset_mock()
        self.widget.setCurrentRow(1)
        self.viewer.clear.assert_called_once()
        self.viewer.document.load.assert_not_called()
        with patch("assistant.controllers.pdf_documents_controller.resolve_executable", return_value="okular"):
            with patch("assistant.controllers.pdf_documents_controller.QMessageBox.warning") as warning:
                self.controller.open_pdf_with_okular(self.widget.currentItem())
        warning.assert_called_once()
        self.context.process_service.open_with.assert_not_called()


if __name__ == "__main__":
    unittest.main()
