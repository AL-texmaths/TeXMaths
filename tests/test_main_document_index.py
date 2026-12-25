import csv
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtWidgets import QApplication, QListWidgetItem

from assistant.gui.tabs.document_tab import DocumentTab
from assistant.gui.widgets.metadata_view import MetadataView
from assistant.gui.widgets.results_list import ResultsList
from assistant.models.pedago import PedagoDoc
from assistant.models.search_filters import SearchFilters
from assistant.services.main_document_index import MainDocumentIndex, MainIndexError
from assistant.services.search_pdf_service import SearchPDFService


ROOT = Path(__file__).resolve().parents[1]
HEADER = "id,reference,niveau,sequence,cle_sequence,utilisation,masquee,type\n"


class MainIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "main.tex").write_text("", encoding="utf-8")
        self.csv = self.root / "main-exercices.csv"
        self.csv.write_text(
            HEADER
            + "0151,0151-a,6e,1,Entiers,evaluation,1,exercice\n"
            + "0151,0151-c,5e,2,Calcul,feuille,0,exercice\n"
            + "activite-1,activite-1,6e,1,Entiers,activite,1,activite\n",
            encoding="utf-8",
        )
        self.index = MainDocumentIndex(self.csv)

    def test_occurrences_are_specific_to_the_version(self):
        self.assertEqual(self.index.occurrences("exercice", "0151"), [])
        self.assertEqual(self.index.occurrences("exercice", "0151-b"), [])
        self.assertEqual(self.index.occurrences("exercice", "0151-a")[0].niveau, "6e")
        self.assertEqual(self.index.occurrences("exercice", "0151-c")[0].niveau, "5e")
        self.assertEqual(len(self.index.occurrences("activite", "activite-1")), 1)

    def test_old_unversioned_csv_is_reported_as_invalid(self):
        self.csv.write_text(
            HEADER + "0151,0151,6e,1,Entiers,evaluation,1,exercice\n",
            encoding="utf-8",
        )
        with self.assertRaises(MainIndexError):
            self.index.read()

    def test_newer_main_keeps_last_index_and_refreshes_staleness(self):
        self.assertEqual(self.index.occurrences("exercice", "0151-a")[0].niveau, "6e")
        self.assertFalse(self.index.stale)
        csv_time = self.csv.stat().st_mtime_ns
        os.utime(self.root / "main.tex", ns=(csv_time + 2_000_000_000,) * 2)
        self.assertEqual(self.index.occurrences("exercice", "0151-a")[0].niveau, "6e")
        self.assertTrue(self.index.stale)
        self.assertEqual(
            MainDocumentIndex(self.csv).occurrences("exercice", "0151-a")[0].niveau, "6e"
        )
        os.utime(self.csv, ns=(csv_time + 3_000_000_000,) * 2)
        self.assertEqual(self.index.occurrences("exercice", "0151-a")[0].niveau, "6e")
        self.assertFalse(self.index.stale)

    def test_stale_index_is_used_and_announced_in_metadata(self):
        csv_time = self.csv.stat().st_mtime_ns
        os.utime(self.root / "main.tex", ns=(csv_time + 2_000_000_000,) * 2)
        doc = PedagoDoc(
            "exercice", "0151-a", self.root / "exercice-0151-a.tex",
            self.root / "doc.pdf", "test",
        )
        view = SimpleNamespace(
            context=SimpleNamespace(main_document_index=self.index),
            pedago_config=SimpleNamespace(metadata=[]),
            _refresh_view=lambda: None,
        )
        MetadataView.show_document(view, doc)
        self.assertIn("6e", view._last_body_html)
        self.assertIn("dernière compilation", view._last_body_html)

    def test_stale_index_filters_results_and_announces_warning(self):
        csv_time = self.csv.stat().st_mtime_ns
        os.utime(self.root / "main.tex", ns=(csv_time + 2_000_000_000,) * 2)
        data_file = self.root / "exercice-0151-data.tex"
        data_file.touch()
        (self.root / "exercice-0151-a.tex").touch()
        doc = PedagoDoc("exercice", "0151", data_file, self.root / "doc.pdf", "test")
        service = SearchPDFService(SimpleNamespace(data={"exercice-0151": doc}), self.index)
        filters = SearchFilters("test", ["exercice"], ["enonce"], 0, "included")
        results_list = Mock()
        status = Mock()
        tab = SimpleNamespace(
            build_search_filters=lambda: filters,
            pdf_filters=SimpleNamespace(empty_selection_message=lambda: ""),
            search_pdf_controller=service,
            context=SimpleNamespace(main_document_index=self.index),
            filter_status=status,
            results_list=results_list,
        )
        DocumentTab.update_results(tab)
        results_list.addItem.assert_called_once_with("exercice-0151")
        self.assertIn("dernière compilation", status.setText.call_args.args[0])

    def test_filter_matches_individual_versions_but_returns_parent(self):
        data_file = self.root / "exercice-0151-data.tex"
        data_file.touch()
        for letter in "abc":
            (self.root / f"exercice-0151-{letter}.tex").touch()
        doc = PedagoDoc("exercice", "0151", data_file, self.root / "doc.pdf", "test")
        activity = PedagoDoc("activite", "activite-1", self.root / "a.tex", self.root / "a.pdf", "test")
        service = SearchPDFService(SimpleNamespace(data={"exercice-0151": doc, "activite-1": activity}), self.index)
        included = SearchFilters("test", ["exercice", "activite"], ["enonce"], 0, "included")
        excluded = SearchFilters("test", ["exercice", "activite"], ["enonce"], 0, "excluded")
        self.assertEqual({key for key, _ in service.search(included)}, {"exercice-0151", "activite-1"})
        self.assertEqual([key for key, _ in service.search(excluded)], ["exercice-0151"])
        (self.root / "exercice-0151-b.tex").unlink()
        self.assertEqual(service.search(excluded), [])

    def test_version_list_and_metadata_use_only_selected_version(self):
        app = QApplication.instance() or QApplication([])
        data_file = self.root / "exercice-0151-data.tex"
        data_file.touch()
        for letter in "abc":
            (self.root / f"exercice-0151-{letter}.tex").touch()
        doc = PedagoDoc("exercice", "0151", data_file, self.root / "doc.pdf", "test")
        context = SimpleNamespace(
            pedago_data_service=SimpleNamespace(data={"exercice-0151": doc}),
            main_document_index=self.index,
        )
        with patch("assistant.gui.widgets.results_list.PdfContextualMenu"):
            listing = ResultsList(context, Mock(), Mock(), Mock())
        self.addCleanup(listing.deleteLater)
        parent = QListWidgetItem("exercice-0151")
        listing.addItem(parent)
        listing.main_presence = "included"
        listing._show_versions(parent, "exercice-0151")
        self.assertEqual([item.text().strip() for item in listing._version_items],
                         ["exercice-0151-a", "exercice-0151-c"])
        listing._remove_versions()
        listing.main_presence = "excluded"
        listing._show_versions(parent, "exercice-0151")
        self.assertEqual([item.text().strip() for item in listing._version_items],
                         ["exercice-0151-b"])

        view = SimpleNamespace(
            context=context,
            pedago_config=SimpleNamespace(metadata=[]),
            _refresh_view=lambda: None,
        )
        MetadataView.show_document(view, doc)
        self.assertNotIn("Présence dans main", view._last_body_html)
        doc.id = "0151-a"
        doc.tex = self.root / "exercice-0151-a.tex"
        MetadataView.show_document(view, doc)
        self.assertIn("6e", view._last_body_html)
        self.assertNotIn("5e", view._last_body_html)
        doc.id = "0151-b"
        doc.tex = self.root / "exercice-0151-b.tex"
        MetadataView.show_document(view, doc)
        self.assertIn("aucune référence indexée", view._last_body_html)
        self.assertIsNotNone(app)


@unittest.skipUnless(shutil.which("lualatex"), "LuaLaTeX indisponible")
class MainIndexLatexTests(unittest.TestCase):
    def test_evaluations_index_real_versions_and_preserve_explicit_versions(self):
        source = r"""
\documentclass{themain}
\makeatletter
\def\run@python#1{}
\makeatother
\begin{document}
\level{6e}
\sequence{Test}\hiddentrue
\simplesheet{0999}
\evaluationAB{}{0151/2,0152/3,0153-c/2}
\evaluation{sujet=B}{{0151/2},{0152/3,0153-a/1}}
\endsequence
\makeatletter
\ExplSyntaxOn
\cs_set_protected:Npn \exercice #1#2 { \typeout{INSERTED:#1} }
\tl_set:Nn \l__main_eval_sujet_tl {A}
\main@eval@insert@exercise {0151}{}{2}
\main@eval@insert@exercise {0152}{}{2}
\tl_set:Nn \l__main_eval_sujet_tl {B}
\main@eval@insert@exercise {0151}{}{2}
\ExplSyntaxOff
\makeatother
\makeatletter
\def\set@eval@exercices#1{\typeout{BAREME:#1}}
\makeatother
\sequence{Visible}\hiddenfalse
\evaluationAB{bareme=false}{0151,0152/3}
\endsequence
\end{document}
"""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "exercices").mkdir()
            for name in ("0151-a", "0151-b", "0152-c"):
                (root / "exercices" / f"exercice-{name}.tex").touch()
            (root / "main.tex").write_text(source, encoding="utf-8")
            env = os.environ.copy()
            env["TEXINPUTS"] = f"{ROOT / 'data/texmf/tex/latex'}//{os.pathsep}"
            result = subprocess.run(
                ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                cwd=root, env=env, capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stdout[-5000:])
            self.assertIn("INSERTED:0151-a", result.stdout)
            self.assertIn("INSERTED:0151-b", result.stdout)
            self.assertIn("INSERTED:0152-c", result.stdout)
            self.assertIn("BAREME:0", result.stdout)
            self.assertIn("BAREME:3", result.stdout)
            self.assertIn("sans version non indexee", result.stdout)
            with (root / "main-exercices.csv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(
                [row["reference"] for row in rows],
                ["0151-a", "0151-b", "0152-c", "0153-c", "0151-b", "0152-c", "0153-a",
                 "0151-a", "0151-b", "0152-c"],
            )
            self.assertEqual([row["masquee"] for row in rows], ["1"] * 7 + ["0"] * 3)


if __name__ == "__main__":
    unittest.main()
