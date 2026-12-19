import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from assistant.gui.widgets.results_list import ResultsList


class ResultsListTests(unittest.TestCase):
    def test_missing_pdf_clears_previous_preview_and_keeps_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            document = SimpleNamespace(
                preview=None, pdf=Path(directory) / "missing.pdf", enonce="source"
            )
            widget = SimpleNamespace(
                context=SimpleNamespace(pedago_data_service=SimpleNamespace(data={"test": document})),
                pdf_viewer=Mock(),
                metadata_view=Mock(),
            )

            with self.assertLogs("assistant.gui.widgets.results_list", level="INFO") as logs:
                ResultsList.load_pdf(widget, SimpleNamespace(text=lambda: "test"))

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
                context=SimpleNamespace(pedago_data_service=SimpleNamespace(data={"test": document})),
                pdf_viewer=Mock(),
                metadata_view=Mock(),
            )

            ResultsList.load_pdf(widget, SimpleNamespace(text=lambda: "test"))

            widget.pdf_viewer.document.load.assert_called_once_with(str(pdf))
            widget.metadata_view.show_document.assert_called_once_with(document)


if __name__ == "__main__":
    unittest.main()
