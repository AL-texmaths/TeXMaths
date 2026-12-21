import logging
from dataclasses import replace
from pathlib import Path
from assistant.utils.resolve import resolve_executable
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QMessageBox


logger = logging.getLogger(__name__)


class PdfDocumentsController:
    def __init__(self, context):
        self.context = context

    def document_for_item(self, item):
        version = item.data(Qt.ItemDataRole.UserRole)
        if version is None:
            return self.context.pedago_data_service.data.get(item.text())

        parent_key, tex_path = version
        document = self.context.pedago_data_service.data[parent_key]
        try:
            enonce = tex_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            logger.exception("Impossible de lire la version %s", tex_path)
            QMessageBox.warning(
                None, "Erreur de lecture",
                f"Impossible de lire le fichier :\n{tex_path}\n{error}",
            )
            return None

        return replace(
            document,
            id=f"{document.id}-{tex_path.stem[-1]}",
            tex=tex_path,
            pdf=tex_path.with_suffix(".pdf"),
            preview=None,
            enonce=enonce,
        )

    def open_pdf_with_adobe(self, item):
        try:
            adobe_exe_path = resolve_executable("adobe", config=self.context.config)
        except FileNotFoundError:
            QMessageBox.information(None, "Adobe Reader non trouvé", "Adobe Reader n'est pas installé ou le chemin n'est pas configuré.")
            return

        document = self.document_for_item(item)
        if document is None:
            return
        pdf_path = document.pdf
        try:
            self.context.process_service.open_with(adobe_exe_path, pdf_path)
        except FileNotFoundError:
            QMessageBox.critical(
                None,
                "Erreur ouverture PDF",
                f"Impossible d'ouvrir le PDF avec Adobe Reader.\nChemin attendu: {adobe_exe_path}\nFichier: {pdf_path}"
            )

    def open_pdf_with_pdfxchange(self, item):
        try:
            pdf_xchange_exe_path = resolve_executable("pdf_xchange", config=self.context.config)
        except FileNotFoundError:
            QMessageBox.information(None, "PDF XChange non trouvé", "PDF XChange n'est pas installé ou le chemin n'est pas configuré.")
            return

        document = self.document_for_item(item)
        if document is None:
            return
        pdf_path = Path(document.pdf).resolve()

        if not pdf_path.exists():
            QMessageBox.warning(None, "Fichier introuvable", f"Fichier PDF introuvable\n{pdf_path}")
            return

        try:
            # PDF XChange: open in fullscreen on page 1. Example CLI:
            # PDFXEdit.exe /A "fullscreen=yes;page=1" "file.pdf"
            self.context.process_service.open_with(
                str(pdf_xchange_exe_path),
                str(pdf_path),
                '/A',
                'fullscreen=yes;page=1',
                place_file_last=False
            )
        except OSError as error:
            QMessageBox.critical(None, "Erreur PDF XChange", str(error))

    def open_pdf_with_okular(self, item):
        try:
            okular_exe_path = resolve_executable("okular", config=self.context.config)
        except FileNotFoundError:
            QMessageBox.information(None, "Okular non trouvé", "Okular n'est pas installé ou le chemin n'est pas configuré.")
            return

        document = self.document_for_item(item)
        if document is None:
            return
        pdf_path = Path(document.pdf).resolve()

        if not pdf_path.exists():
            QMessageBox.warning(None, "Fichier introuvable", f"Fichier PDF introuvable\n{pdf_path}")
            return

        try:
            self.context.process_service.open_with(okular_exe_path, pdf_path)
        except OSError as error:
            QMessageBox.critical(None, "Erreur Okular", str(error))

    def open_tex_in_vscode(self, item):
        try:
            code_path_exe = resolve_executable("code", config=self.context.config)
        except FileNotFoundError:
            QMessageBox.information(None, "VS Code non trouvé", "VS Code n'est pas installé ou le chemin n'est pas configuré.")
            return

        document = self.document_for_item(item)
        if document is None:
            return
        tex_path = document.tex

        if not tex_path.exists():
            QMessageBox.warning(None, "Fichier introuvable", f"Fichier .tex introuvable\n{tex_path}")
            return

        try:
            self.context.process_service.open_with(code_path_exe, tex_path)
        except OSError as error:
            QMessageBox.critical(None, "Erreur VS Code", str(error))

    def copy_enonce_for_item(self, item):
        document = self.document_for_item(item)
        if document is None:
            return
        enonce = document.enonce

        if not enonce:
            QMessageBox.information(None, "Exemple minimal", "Aucun énoncé LaTeX n'est disponible pour cet item")
            return

        clipboard = QGuiApplication.clipboard()
        clipboard.setText(enonce)
        QMessageBox.information(None, "Exemple minimal", "Exemple minimal copié dans le presse papier")

    def copy_title_for_item(self, item):
        document = self.document_for_item(item)
        if document is None:
            return
        title = document.tex.stem

        clipboard = QGuiApplication.clipboard()
        clipboard.setText(title)