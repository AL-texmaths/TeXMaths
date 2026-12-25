from __future__ import annotations

import re
from html import escape

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtWebEngineWidgets import QWebEngineView

from assistant.utils.misc import camel_to_sentence
from assistant.models.pedago import PedagoDoc
from assistant.services.main_document_index import MainIndexError, STALE_INDEX_MESSAGE


class MetadataView(QWidget):
    """
    Widget responsable de l'affichage des métadonnées d'un document.

    API publique :
        metadata_view.show_document(document)
        metadata_view.refresh_theme()
    """

    def __init__(self, context, parent=None):
        super().__init__(parent)

        self.context = context
        self.pedago_config = context.config.settings.pedago_service

        self._last_body_html = None
        self.last_info_html = None

        layout = QVBoxLayout(self)

        if QWebEngineView is not None:
            self.info_view = QWebEngineView()
            self.info_view.loadFinished.connect(self._on_info_loaded)
            layout.addWidget(self.info_view)

        else:
            label = QLabel()
            label.setWordWrap(True)
            layout.addWidget(label)

            class LabelWrapper:

                def __init__(self, widget):
                    self.widget = widget

                def setHtml(self, html_content, base_url=None):
                    try:
                        self.widget.setText(html_content)
                    except Exception:
                        text = re.sub(r"<[^>]+>", "", html_content)
                        self.widget.setText(text)

            self.info_view = LabelWrapper(label)

    # ==========================================================
    # API PUBLIQUE
    # ==========================================================

    def wrap_with_katex_and_style(self, body_html: str) -> str:
        """
        Retourne le HTML complet avec KaTeX pour l'affichage.
        """
        bg_color, fg_color = self._get_palette_colors()
    
        return self.context.html_service.render_document_metadata(
            body_html,
            bg_color=bg_color,
            fg_color=fg_color,
            font=self.font()
        )
        


    def show_document(self, document: PedagoDoc):
        """
        Affiche les métadonnées d'un document.
        """
        html_parts = []

        if document.type == "activite" or (
            document.type == "exercice" and not document.tex.name.endswith("-data.tex")
        ):
            try:
                occurrences = self.context.main_document_index.occurrences(
                    document.type, document.id
                )
            except MainIndexError as error:
                html_parts.append(f"<p><b>Présence dans main :</b> {escape(str(error))}</p>")
            else:
                heading = "Présence dans main"
                if self.context.main_document_index.stale:
                    html_parts.append(f"<p><i>{escape(STALE_INDEX_MESSAGE)}</i></p>")
                if occurrences:
                    lines = []
                    locations = dict.fromkeys(
                        (item.niveau, item.sequence, item.cle_sequence, item.utilisation)
                        for item in occurrences
                    )
                    for niveau, sequence, chapter, utilisation in locations:
                        usage = {
                            "feuille": "feuille d'exercices",
                            "evaluation": "évaluation",
                            "activite": "activité",
                        }[utilisation]
                        chapter = chapter.replace("_", " ")
                        lines.append(
                            "<li>"
                            f"{escape(niveau)} — chapitre "
                            f"{escape(sequence)} : {escape(chapter)} — {usage}"
                            "</li>"
                        )
                    html_parts.append(
                        f"<p><b>{heading} :</b></p>"
                        f"<ul>{''.join(lines)}</ul>"
                    )
                else:
                    html_parts.append(
                        f"<p><b>{heading} :</b> "
                        "aucune référence indexée.</p>"
                    )

        for key in self.pedago_config.metadata:

            value = getattr(document, key)
            if value is None:
                continue

            title = f"<b>{camel_to_sentence(key)} :</b>"

            if isinstance(value, str):

                content = self.wrap_with_katex_and_style(value)
                html_parts.append(
                    f"<p>{title} {content}</p>"
                )

            elif isinstance(value, list):

                items = "".join(
                    f"<li>{self.wrap_with_katex_and_style(str(v))}</li>"
                    for v in value
                )
                items = "".join(
                    f"<li>{self.wrap_with_katex_and_style(str(v))}</li>"
                    for v in value
                )

                html_parts.append(f"<p>{title}</p><ul>{items}</ul>")

            else:

                html_parts.append(f"<p>{title} {value}</p>")
        
        self._last_body_html = (
            "\n".join(html_parts)
            if html_parts
            else "<p><i>Aucune information</i></p>"
        )

        self._refresh_view()

    def refresh_theme(self):
        """
        À appeler après un changement de thème.
        """
        QTimer.singleShot(0, self._refresh_view)

    # ==========================================================
    # INTERNE
    # ==========================================================

    def _get_palette_colors(self):

        try:
            palette = self.palette()

            bg_color = (
                palette.color(QPalette.Window).name()
            )

            fg_color = (
                palette.color(QPalette.WindowText).name()
            )

        except Exception:
            bg_color = None
            fg_color = None

        return bg_color, fg_color

    def _refresh_view(self):

        bg_color, fg_color = self._get_palette_colors()
        
        full_html = self.context.html_service.render_document_metadata(
            self._last_body_html,
            bg_color=bg_color,
            fg_color=fg_color,
            font=self.font()
        )

        katex_path = self.context.paths.katex
        if katex_path is not None:
            base_url = QUrl.fromLocalFile(str(katex_path) + "/")
        else:
            base_url = QUrl("https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/")

        self.last_info_html = full_html

        self.info_view.setHtml(
            full_html,
            base_url,
        )

    def _on_info_loaded(self, ok: bool):

        if ok:
            return

        print(
            "[MetadataView] QWebEngineView failed to load HTML"
        )

        if self.last_info_html:
            print(self.last_info_html[:2000])