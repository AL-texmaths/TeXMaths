import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QWidget

from assistant.gui.tabs.enonce_tab import EnonceTab
from assistant.services.enonce_service import EnonceService, render_enonce
from assistant.services.html_service import HtmlService


class EnonceServiceTests(unittest.TestCase):
    def test_search_reads_categories_and_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "definitions" / "niveau").mkdir(parents=True)
            (root / "regles").mkdir()
            (root / "definitions" / "niveau" / "fraction.tex").write_text(
                "Une proportion\n$\\dfrac{1}{2}$", encoding="utf-8"
            )
            (root / "regles" / "somme.tex").write_text("Fraction et somme", encoding="utf-8")
            service = EnonceService(root)
            entries = service.load()
            self.assertEqual(len(entries), 2)
            self.assertEqual(len(service.search(entries, r"(?=.*proportion)(?=.*dfrac)")), 1)
            self.assertEqual(len(service.search(entries, "FRACTION", "regles")), 1)
            self.assertEqual(service.search(entries, ""), [])
            with self.assertRaises(re.error):
                service.search(entries, "[")

    def test_render_math_lists_and_unsupported_environment(self):
        source = (
            r"\defined{Aire $x^2$} \begin{itemize}[label=$-$]"
            r"\item $a<b$ \end{itemize}"
            r"\begin{tikzpicture}\draw (0,0);\end{tikzpicture}"
        )
        html, unsupported = render_enonce(source)
        self.assertIn(r"<strong>Aire $x^2$</strong>", html)
        self.assertIn(r"<ul><li> $a&lt;b$ </ul>", html)
        self.assertIn(r"<pre>\begin{tikzpicture}\draw (0,0);\end{tikzpicture}</pre>", html)
        self.assertTrue(unsupported)
        self.assertNotIn("[label=", html)


class EnonceTabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_search_filter_preview_refresh_and_error(self):
        class FakeWebView(QWidget):
            def __init__(self):
                super().__init__()
                self.html = ""

            def setHtml(self, html, base_url):
                self.html = html
                self.base_url = base_url

        with tempfile.TemporaryDirectory() as directory:
            latex = Path(directory)
            root = latex / "enonces"
            (root / "definitions").mkdir(parents=True)
            (root / "regles").mkdir()
            source = root / "definitions" / "cercle.tex"
            source.write_text(r"\defined{Cercle} de rayon $r$.", encoding="utf-8")
            (root / "regles" / "rayon.tex").write_text("Rayon", encoding="utf-8")
            theme = SimpleNamespace(
                colors=SimpleNamespace(bg="#fff", fg="#000"),
                style=SimpleNamespace(font=SimpleNamespace(family="serif")),
            )
            context = SimpleNamespace(
                paths=SimpleNamespace(latex=latex, katex=latex / "katex"),
                theme_service=SimpleNamespace(get_current_theme=lambda: theme),
                html_service=HtmlService(),
            )
            with patch("assistant.gui.tabs.enonce_tab.QWebEngineView", FakeWebView):
                tab = EnonceTab(context)
                preview = tab.findChild(FakeWebView)
                assert preview is not None
                self.assertEqual(tab.results.count(), 0)
                tab.search_input.setText("rayon")
                tab.update_results()
                self.assertEqual(tab.results.count(), 2)
                self.assertIn("<strong>Cercle</strong>", preview.html)
                tab.category.setCurrentIndex(tab.category.findData("regles"))
                self.assertEqual(tab.results.count(), 1)
                self.assertIn("rayon", preview.html)
                tab.search_input.setText("[")
                tab.update_results()
                self.assertEqual(tab.results.count(), 0)
                self.assertIn("Regex invalide", tab.status.text())
                tab.category.setCurrentIndex(0)
                tab.search_input.setText("nouveau")
                source.write_text("nouveau $x$", encoding="utf-8")
                tab.reload()
                self.assertEqual(tab.results.count(), 1)
                self.assertIn("nouveau $x$", preview.html)
                source.unlink()
                (root / "regles" / "rayon.tex").unlink()
                (root / "definitions").rmdir()
                (root / "regles").rmdir()
                root.rmdir()
                tab.reload()
                self.assertIn("Impossible de charger", tab.status.text())
                tab.update_results()
                self.assertIn("Impossible de charger", tab.status.text())
                tab.close()
                tab.deleteLater()


if __name__ == "__main__":
    unittest.main()
