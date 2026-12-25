import csv
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtCore import Qt, Signal
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QListWidget, QWidget

from assistant.gui.tabs.document_tab import DocumentTab
from assistant.gui.widgets.metadata_view import MetadataView
from assistant.gui.widgets.pdf_filters import PDFFiltersButton
from assistant.models.config import PDFFiltersModel
from assistant.models.pedago import PedagoDoc
from assistant.models.search_filters import SearchFilters
from assistant.services.main_document_index import MainDocumentIndex, MainIndexError
from assistant.services.search_pdf_service import SearchPDFService


FIELDS = [
    "id", "reference", "niveau", "sequence", "cle_sequence",
    "utilisation", "masquee", "type",
]
ROWS = [
    ["0151", "0151-c", "6e", "1", "Entiers_naturels", "feuille", "0", "exercice"],
    ["0151", "0151", "6e", "1", "Entiers_naturels", "evaluation", "0", "exercice"],
    ["0151", "0151-c", "5e", "2", "Autre_<chapitre>", "feuille", "1", "exercice"],
    ["0151", "0151-d", "5e", "2", "Autre_<chapitre>", "feuille", "0", "exercice"],
    ["0152", "0152-a", "5e", "3", "Calcul", "evaluation", "1", "exercice"],
    ["0151-1", "0151-1", "6e", "1", "Entiers_naturels", "activite", "1", "activite"],
    ["nom-avec-tirets-2", "nom-avec-tirets-2", "5e", "2", "Autre", "activite", "1", "activite"],
]


class MainIndexTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "main-exercices.csv"
        self.path.with_name("main.tex").touch()
        self.write_rows(ROWS)
        self.index = MainDocumentIndex(self.path)

    def write_rows(self, rows):
        with self.path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            writer.writerows(rows)

    def test_base_id_versions_duplicates_and_refresh(self):
        occurrences = self.index.occurrences("exercice", "0151-a")
        self.assertEqual(len(occurrences), 4)
        self.assertEqual(occurrences[0].niveau, "6e")
        self.assertTrue(occurrences[2].masquee)
        self.assertEqual(self.index.occurrences("exercice", "9999"), [])
        self.assertEqual(len(self.index.occurrences("activite", "0151-1")), 1)
        self.assertEqual(self.index.occurrences("activite", "0151-2"), [])
        self.assertEqual(len(self.index.occurrences("activite", "nom-avec-tirets-2")), 1)
        self.assertEqual(self.index.occurrences("activite", "nom-avec-tirets-1"), [])

        self.write_rows([ROWS[4]])
        self.assertEqual(self.index.occurrences("exercice", "0151"), [])
        self.assertEqual(self.index.occurrences("exercice", "0152")[0].utilisation, "evaluation")

    def test_missing_or_invalid_index_is_not_treated_as_empty_and_recovers(self):
        self.assertTrue(self.index.occurrences("exercice", "0151"))
        with self.path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS[:-1])
            writer.writerow(ROWS[0][:-1])
        with self.assertRaises(MainIndexError):
            self.index.read()
        self.write_rows([["0151", "0151-c", "6e", "1", "Entiers", "inconnu", "0", "exercice"]])
        with self.assertRaises(MainIndexError):
            self.index.read()
        self.write_rows([["nom-1", "nom-2", "6e", "1", "Entiers", "activite", "0", "activite"]])
        with self.assertRaises(MainIndexError):
            self.index.read()
        self.path.unlink()
        with self.assertRaises(MainIndexError):
            self.index.read()
        self.write_rows(ROWS)
        self.assertTrue(self.index.occurrences("exercice", "0151"))

    def test_outdated_index_is_not_treated_as_current(self):
        self.assertTrue(self.index.occurrences("exercice", "0151"))
        source = self.path.with_name("main.tex")
        newer = self.path.stat().st_mtime_ns + 1_000_000_000
        os.utime(source, ns=(newer, newer))
        with self.assertRaisesRegex(MainIndexError, "plus récent"):
            self.index.read()

    def test_search_filters_exercises_and_exact_activities(self):
        documents = {
            "used": SimpleNamespace(type="exercice", id="0151", titre="abc"),
            "used-version": SimpleNamespace(type="exercice", id="0151-d", titre="abc"),
            "free": SimpleNamespace(type="exercice", id="0999", titre="abc"),
            "activity": SimpleNamespace(type="activite", id="0151-1", titre="abc"),
            "free-activity": SimpleNamespace(type="activite", id="0151-2", titre="abc"),
            "other": SimpleNamespace(type="flash", id="0151-1", titre="abc"),
        }
        service = SearchPDFService(SimpleNamespace(data=documents), self.index)
        filters = SearchFilters("abc", ["exercice", "activite", "flash"], ["titre"], 0)
        self.assertEqual(len(service.search(filters)), 6)
        filters.main_presence = "included"
        self.assertEqual([key for key, _ in service.search(filters)], ["activity", "used", "used-version"])
        filters.main_presence = "excluded"
        self.assertEqual([key for key, _ in service.search(filters)], ["free", "free-activity"])
        self.path.unlink()
        with self.assertRaises(MainIndexError):
            service.search(filters)

    def test_metadata_precedes_other_fields_and_preserves_ambiguity(self):
        class FakeInfoView(QWidget):
            loadFinished = Signal(bool)

            def setHtml(self, *_args):
                pass

        context = SimpleNamespace(
            main_document_index=self.index,
            config=SimpleNamespace(settings=SimpleNamespace(
                pedago_service=SimpleNamespace(metadata=["source"])
            )),
            html_service=SimpleNamespace(
                render_document_metadata=lambda body, **_kwargs: body
            ),
            paths=SimpleNamespace(katex=None),
        )
        with patch("assistant.gui.widgets.metadata_view.QWebEngineView", FakeInfoView):
            widget = MetadataView(context)
        self.addCleanup(widget.close)
        document = PedagoDoc(
            type="exercice", id="0151-a", tex=Path("a.tex"),
            pdf=Path("a.pdf"), enonce="", source="Source",
        )
        widget.show_document(document)
        html = widget._last_body_html
        assert html is not None
        self.assertLess(html.index("Présence dans main"), html.index("Source"))
        self.assertIn("toutes versions", html)
        self.assertIn("6e — chapitre 1 : Entiers naturels", html)
        self.assertIn("feuille d'exercices", html)
        self.assertIn("évaluation", html)
        self.assertIn("5e — chapitre 2 : Autre &lt;chapitre&gt;", html)
        self.assertEqual(html.count("5e — chapitre 2"), 1)
        self.assertNotIn("0151", html)
        self.assertNotIn("séquence masquée", html)

        document.type = "activite"
        document.id = "0151-1"
        widget.show_document(document)
        html = widget._last_body_html
        assert html is not None
        self.assertIn("6e — chapitre 1 : Entiers naturels — activité", html)
        self.assertNotIn("0151", html)
        self.assertNotIn("toutes versions", html)

        document.id = "0151-2"
        widget.show_document(document)
        html = widget._last_body_html
        assert html is not None
        self.assertIn("aucune référence indexée", html)
        self.path.unlink()
        widget.show_document(document)
        html = widget._last_body_html
        assert html is not None
        self.assertIn("indisponible", html)
        self.assertNotIn("aucune référence indexée", html)


class MainFilterWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_selection_persistence_reset_and_restoration(self):
        filters = PDFFiltersModel()
        button = PDFFiltersButton(filters)
        self.addCleanup(button.close)
        button.set_items(["exercice", "activite"], ["titre"])
        button.main_presence_buttons["included"].setChecked(True)
        self.assertEqual(filters.main_presence, "included")
        self.assertIn("•", button.text())
        self.assertIn("Présents", button.toolTip())
        saved = PDFFiltersModel.model_validate_json(filters.model_dump_json())
        self.assertEqual(saved.main_presence, "included")
        button.reset_filters()
        self.assertEqual(filters.main_presence, "all")
        button.set_filters(saved)
        self.assertTrue(button.main_presence_buttons["included"].isChecked())

    def test_selecting_presence_in_open_filter_popup(self):
        button = PDFFiltersButton(PDFFiltersModel())
        self.addCleanup(button.close)
        button.set_items(["exercice"], ["titre"])
        button.show()
        button.menu().popup(button.mapToGlobal(button.rect().bottomLeft()))
        self.app.processEvents()
        QTest.mouseClick(button.main_presence_buttons["excluded"], Qt.MouseButton.LeftButton)
        self.assertEqual(button.filters.main_presence, "excluded")
        self.assertTrue(button.menu().isVisible())
        button.menu().close()

    def test_document_tab_reports_missing_index(self):
        import json
        from assistant.models.config import Config

        config = Config.model_validate(json.loads(
            Path("assistant/default_data/config.json").read_text(encoding="utf-8")
        ))
        documents = {
            "used": SimpleNamespace(type="exercice", id="0151", titre="abc"),
            "activity": SimpleNamespace(type="activite", id="0151-1", titre="abc"),
            "free": SimpleNamespace(type="activite", id="0151-2", titre="abc"),
            "other": SimpleNamespace(type="flash", id="0151-1", titre="abc"),
        }
        data = SimpleNamespace(
            data=documents, refresh=lambda: None,
            get_types=lambda: ["exercice", "activite", "flash"],
            get_fields=lambda: ["titre"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "main-exercices.csv"
            path.with_name("main.tex").touch()
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(FIELDS)
                writer.writerows([ROWS[0], ROWS[5]])
            index = MainDocumentIndex(path)
            context = SimpleNamespace(
                config=config,
                pedago_data_service=data,
                search_pdf_service=SearchPDFService(data, index),
                persistence_service=SimpleNamespace(save_config=Mock()),
            )

            class FakeViewer:
                def __init__(self, fit_mode=None):
                    self.view = QWidget()

            class FakeResults(QListWidget):
                def __init__(self, *_args):
                    super().__init__()

            with patch("assistant.gui.tabs.document_tab.PdfViewerWidget", FakeViewer), \
                 patch("assistant.gui.tabs.document_tab.MetadataView", lambda _context: QWidget()), \
                 patch("assistant.gui.tabs.document_tab.ResultsList", FakeResults):
                tab = DocumentTab(context)
                tab.load_data()
                tab.sort_order_combo.setCurrentIndex(0)
                tab.search_input.setText("abc")
                tab.update_results()
                self.assertEqual(tab.results_list.count(), 4)
                tab.pdf_filters.main_presence_buttons["included"].setChecked(True)
                self.assertEqual(tab.results_list.count(), 2)
                self.assertIn("exercices et activités", tab.filter_status.text())
                tab.pdf_filters.main_presence_buttons["excluded"].setChecked(True)
                self.assertEqual(tab.results_list.count(), 1)
                self.assertEqual(tab.results_list.item(0).text(), "free")
                path.unlink()
                tab.update_results()
                self.assertEqual(tab.results_list.count(), 0)
                self.assertIn("indisponible", tab.filter_status.text())
                tab.pdf_filters.main_presence_buttons["all"].setChecked(True)
                self.assertEqual(tab.results_list.count(), 4)
                tab.cancel_pending_filter_save()
                tab.close()


if __name__ == "__main__":
    unittest.main()
