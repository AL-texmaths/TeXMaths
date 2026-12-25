import logging
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QListWidget, QListWidgetItem
from assistant.gui.widgets.metadata_view import MetadataView
from assistant.controllers.pdf_documents_controller import PdfDocumentsController
from assistant.gui.menus.pdf_contextual_menu import PdfContextualMenu
from assistant.services.exercise_versions import exercise_versions
from assistant.services.main_document_index import MainIndexError

logger = logging.getLogger(__name__)


class ResultsList(QListWidget):
    def __init__(
            self,
            context,
            pdf_viewer,
            pdf_documents_controller: PdfDocumentsController,
            metadata_view: MetadataView
            ):
        super().__init__()
        self.context = context
        self.pdf_viewer = pdf_viewer
        self.pdf_documents_controller = pdf_documents_controller
        self.metadata_view = metadata_view
        self._expanded_key = None
        self._version_items = []
        self.main_presence = "all"
        self.itemClicked.connect(self.load_pdf)
        self.itemSelectionChanged.connect(self.on_selection_changed)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(
            self.show_results_context_menu
            )
    
        self.pdf_context_menu = PdfContextualMenu(self.context, self, self.pdf_documents_controller)
    
    def on_selection_changed(self):
        """Appelé quand la sélection change (par clic, flèches, focus)"""
        current_item = self.currentItem()
        if current_item is None or not current_item.isSelected():
            self._remove_versions()
            return

        version = current_item.data(Qt.ItemDataRole.UserRole)
        if version is None:
            key = current_item.text()
            if key != self._expanded_key:
                self._remove_versions()
                self._show_versions(current_item, key)
        self.load_pdf(current_item)

    def clear(self):
        self._expanded_key = None
        self._version_items.clear()
        super().clear()

    def _remove_versions(self):
        with QSignalBlocker(self):
            for item in self._version_items:
                self.takeItem(self.row(item))
        self._version_items.clear()
        self._expanded_key = None

    def _show_versions(self, item, key):
        document = self.context.pedago_data_service.data.get(key)
        if document is None:
            return
        paths = exercise_versions(document.tex)
        if not paths:
            return

        if self.main_presence != "all":
            try:
                entries = self.context.main_document_index.read()
            except MainIndexError as error:
                logger.warning("Impossible de filtrer les versions : %s", error)
                return
            paths = [
                path for path in paths
                if (("exercice", f"{document.id}-{path.stem[-1]}") in entries)
                == (self.main_presence == "included")
            ]
        self._expanded_key = key
        row = self.row(item) + 1
        for path in paths:
            version_item = QListWidgetItem(f"    {path.stem}")
            version_item.setData(Qt.ItemDataRole.UserRole, (key, path))
            version_item.setForeground(
                self.palette().brush(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text)
            )
            self.insertItem(row, version_item)
            self._version_items.append(version_item)
            row += 1
    
    def load_pdf(self, item):

        key = item.text()
        document = self.pdf_documents_controller.document_for_item(item)
        if document is None:
            self.pdf_viewer.clear()
            return

        if document.preview and document.preview.is_file():
            self.pdf_viewer.document.load(str(document.preview))
        elif document.pdf and document.pdf.is_file():
            self.pdf_viewer.document.load(str(document.pdf))
        else:
            self.pdf_viewer.clear()
            logger.info("Aucun PDF disponible pour %s : %s", key, document.pdf)

        self.metadata_view.show_document(document)

        self.current_enonce = document.enonce
    
    def show_results_context_menu(self, position):
        item = self.itemAt(position)
        if item is None:
            return

        self.setCurrentItem(item)
        self.pdf_context_menu.current_item = item

        self.pdf_context_menu.exec_(self.viewport().mapToGlobal(position))
