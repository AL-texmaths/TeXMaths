import re
from html import escape

from PySide6.QtCore import Qt, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QComboBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton,
    QSplitter, QVBoxLayout, QWidget,
)

from assistant.app.logger import logger
from assistant.gui.widgets.regex_help import install_regex_help
from assistant.gui.widgets.search_input import SearchInput
from assistant.services.enonce_service import EnonceService, render_enonce


class EnonceTab(QWidget):
    def __init__(self, context):
        super().__init__()
        self.context = context
        self.service = EnonceService(context.paths.latex / "enonces")
        self.entries = []
        self.load_error = None

        self.results = QListWidget()
        self.search_input = SearchInput(self.update_results, self.results)
        self.search_input.setPlaceholderText("Regex sur le type, le nom ou le contenu")
        self.regex_help = install_regex_help(self.search_input, self.count_matches)
        self.category = QComboBox()
        self.category.currentIndexChanged.connect(self.update_results)
        refresh = QPushButton("Actualiser")
        refresh.clicked.connect(self.reload)
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.preview = QWebEngineView()
        self.results.currentItemChanged.connect(self.refresh_preview)

        controls = QHBoxLayout()
        controls.addWidget(self.category, 1)
        controls.addWidget(refresh)
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.search_input)
        left_layout.addLayout(controls)
        left_layout.addWidget(self.status)
        left_layout.addWidget(self.results)
        left = QWidget()
        left.setLayout(left_layout)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(left)
        splitter.addWidget(self.preview)
        splitter.setSizes([400, 600])
        layout = QVBoxLayout(self)
        layout.addWidget(splitter)
        self.reload()

    def reload(self):
        selected = self.category.currentData()
        try:
            entries = self.service.load()
        except (OSError, UnicodeError) as error:
            logger.exception("Impossible de charger les énoncés")
            self.entries = []
            self.load_error = f"Impossible de charger les énoncés : {error}"
            self.results.clear()
            self.status.setText(self.load_error)
            self.refresh_preview()
            return
        self.entries = entries
        self.load_error = None
        self.category.blockSignals(True)
        self.category.clear()
        self.category.addItem("Tous les types", "")
        for category in sorted({entry.category for entry in entries}):
            self.category.addItem(category, category)
        index = self.category.findData(selected)
        self.category.setCurrentIndex(max(index, 0))
        self.category.blockSignals(False)
        self.update_results()

    def count_matches(self, pattern):
        try:
            return len(self.service.search(self.entries, pattern, self.category.currentData()))
        except re.error:
            return 0

    def update_results(self):
        if self.load_error:
            self.status.setText(self.load_error)
            return
        current = self.results.currentItem()
        previous = current.data(Qt.ItemDataRole.UserRole).path if current else None
        try:
            matches = self.service.search(
                self.entries, self.search_input.text(), self.category.currentData()
            )
        except re.error as error:
            self.results.clear()
            self.status.setText(f"Regex invalide : {error}")
            self.refresh_preview()
            return

        self.results.clear()
        for entry in matches:
            item = QListWidgetItem(f"{entry.category} / {entry.path.stem}")
            item.setData(Qt.ItemDataRole.UserRole, entry)
            self.results.addItem(item)
        self.status.setText(f"{len(matches)} résultat(s)")
        if matches:
            index = next((i for i, entry in enumerate(matches) if entry.path == previous), 0)
            self.results.setCurrentRow(index)
        else:
            self.refresh_preview()

    def refresh_preview(self, *_args):
        item = self.results.currentItem()
        body = ""
        if item:
            entry = item.data(Qt.ItemDataRole.UserRole)
            content, unsupported = render_enonce(entry.source)
            warning = (
                "<p>Certains éléments LaTeX ne peuvent pas être rendus ; "
                "consultez le source ci-dessous.</p>" if unsupported else ""
            )
            body = (
                f"<h2>{escape(entry.path.stem)}</h2>"
                f"<p>Type : {escape(entry.category)}</p>{warning}"
                f"<div>{content}</div><hr>"
                f"<details><summary>Source LaTeX</summary><pre>{escape(entry.source)}</pre></details>"
            )
        theme = self.context.theme_service.get_current_theme()
        html = self.context.html_service.render_document_metadata(
            body, bg_color=theme.colors.bg, fg_color=theme.colors.fg,
            font=theme.style.font,
        )
        katex_path = self.context.paths.katex
        base_url = (
            QUrl.fromLocalFile(str(katex_path) + "/") if katex_path is not None
            else QUrl("https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/")
        )
        self.preview.setHtml(html, base_url)
