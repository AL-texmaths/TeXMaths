#main_window.py
from assistant.app.logger import logger, logger_wraper
from assistant.app.application_context import create_context
from assistant.gui.action import ActionDefinition
from assistant.gui.actions_manager import ActionManager
from assistant.gui.menus.theme_menu_builder import ThemeMenuBuilder
from assistant.gui.menus.catalogue_menu_builder import CatalogueMenuBuilder
from assistant.gui.panels.regex_panel import RegexPanel
from assistant.gui.panels.preview_panel import PreviewPanel
from assistant.gui.panels.progression_panel import ProgressionPanel
from assistant.controllers.theme_controller import ThemeController
from assistant.gui.dialogs.unused_items_dialog import UnusedItemsDialog
from assistant.gui.dialogs.diagnostic_dialog import DiagnosticDialog
from assistant.gui.tabs.document_tab import DocumentTab
from assistant.gui.tabs.enonce_tab import EnonceTab
from assistant.services.latex_service import LatexService
from assistant.services.update_data_service import UpdateDataService
from assistant.services.environment_service import EnvironmentService
from assistant.services.check_database_service import CheckDatabaseService
from assistant.services.extract_flash_preview_service import FlashPreviewService
from assistant.utils.textools import update_code_index as build_code_index

from PySide6.QtCore import QTimer
from PySide6.QtGui import Qt, QAction, QActionGroup, QCloseEvent, QResizeEvent
from PySide6.QtWidgets import (
    QMenuBar,
    QMenu,
    QSplitter,
    QHBoxLayout,
    QTabWidget,
    QFileDialog,
    QWidget,
    QMessageBox,
    QProgressDialog
)
from PySide6.QtGui import QKeySequence, QShortcut

from pathlib import Path
import json


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.context = create_context(self)
        logger.info("app context created")
        if self.context.paths.latex is None:
            QMessageBox.critical(
                self,
                "Error",
                "LaTeX path is not set. Please check your configuration.",
            )
            raise ValueError("LaTeX(data/latex/) path is not set.")
        self.settings = self.context.config.settings
        self.action_manager = ActionManager(self)
        self.current_file_path = self.context.session_controller.get_current_file()
        self.init_window_and_settings()
        self.init_services()

        self.register_actions()
        self.init_regex_panel()
        self.init_progression_pannel()
        self.init_preview_panel()
        self.init_connect_signals()
        self.main_layout = QHBoxLayout(self)
        self.init_menu()
        self.init_splitter()
    
        self.context.theme_service.apply(self)
        self.update_search()
        self.regex_panel.search_line.setFocus()

        self.init_tab_shortcuts()

        # Initialize save timers for debouncing
        self._save_gui_settings_timer = QTimer()
        self._save_gui_settings_timer.setSingleShot(True)
        self._save_gui_settings_timer.timeout.connect(self._save_gui_settings_debounced)
        
        # Connect splitter changes to debounced save
        self.splitter.splitterMoved.connect(self._schedule_save_gui_settings)

        # Exécuté une seule fois, une fois la fenêtre affichée.
        QTimer.singleShot(0, self.auto_update_data_index)

    def init_tab_shortcuts(self):
        self.shortcut_tab_1 = QShortcut(QKeySequence("Ctrl+&"), self)
        self.shortcut_tab_1.activated.connect(self.go_tab_1)

        self.shortcut_tab_2 = QShortcut(QKeySequence("Ctrl+é"), self)
        self.shortcut_tab_2.activated.connect(self.go_tab_2)

        self.shortcut_tab_3 = QShortcut(self)
        self.shortcut_tab_3.setKeys([QKeySequence("Ctrl+3"), QKeySequence('Ctrl+"')])
        self.shortcut_tab_3.activated.connect(self.go_tab_3)

    def go_tab_1(self):
        self.tab_widget.setCurrentIndex(0)
        QTimer.singleShot(0, self.regex_panel.search_line.setFocus)
    
    def go_tab_2(self):
        self.tab_widget.setCurrentIndex(1)

    def go_tab_3(self):
        self.tab_widget.setCurrentIndex(2)

    def init_services(self):

        self.theme_controller = ThemeController(
            theme_service=self.context.theme_service,
            persistence_service=self.context.persistence_service,
            config=self.context.config,
            on_theme_changed=self.apply_current_theme
        )

        self.latex_service = LatexService(self.context)
        self.extract_flash_preview_service = FlashPreviewService(self.context)
        self.environment_service = EnvironmentService(self.context.paths.latex)
        self._data_update_running = False

    def init_connect_signals(self):

        self.regex_panel.catalogue_combo.currentTextChanged.connect(
            self.catalogue_changed
        )
        self.regex_panel.type_combo.currentTextChanged.connect(
            self.type_changed
        )

        self.regex_panel.view_mode_combo.currentTextChanged.connect(
            self.preview_panel.refresh_view
        )

        self.regex_panel.list_widget.currentRowChanged.connect(
            self.preview_panel.refresh_view
        )

        self.progression_panel.progression_tree.currentItemChanged.connect(
            lambda current, _: self.on_progression_item_selected(current)
        )

    def set_left_focus(self):
        if self.regex_panel.last_focused is not None:
            self.regex_panel.last_focused.setFocus()
        else:
            self.regex_panel.search_line.setFocus()
    
    def set_right_focus(self):
        self.progression_panel.progression_tree.setFocus()

    def reload_window_title(self):
        current_file_path = self.context.session_controller.get_current_file()
        if current_file_path is None:
            current_file_path = "No file"
        self.setWindowTitle(self.settings.gui.main_window.title + " - " + str(current_file_path))

    @logger_wraper
    def init_window_and_settings(self):
        self.reload_window_title()
        self.resize(
            self.settings.gui.main_window.width,
            self.settings.gui.main_window.height
            )
        self.unused_items_dialog = None
        self.save_at_close = True

    def init_splitter(self):
        
        self.splitter = QSplitter(Qt.Horizontal)

        self.splitter.addWidget(self.regex_panel)
        self.splitter.addWidget(self.preview_panel)
        self.splitter.addWidget(self.progression_panel)

        splitter_size = self.settings.gui.splitter.size
        self.splitter.setSizes(splitter_size)

        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(self.splitter, "Progression")
        self.document_tab = DocumentTab(self.context)
        self.document_tab.load_data()
        self.tab_widget.addTab(self.document_tab, "Documents")
        self.enonce_tab = EnonceTab(self.context)
        self.tab_widget.addTab(self.enonce_tab, "Énoncés")
        self.tabs = [self.tab_widget, self.document_tab, self.enonce_tab]

        self.main_layout.addWidget(self.tab_widget)

    def init_regex_panel(self):

        default_code = self.settings.current.catalogue
        if default_code is None:
            default_code = self.context.catalogue_service.get_catalogue_names()[0]
        default_catalogue_label =self.context.code_service.display_name(default_code)
    
        self.regex_panel = RegexPanel(
            self.context.search_service,
            analysis_service=self.context.progression_analysis_service,
            default_catalogue_label=default_catalogue_label,
            default_type_label=self.context.session_controller.get_type()
        )

    def init_progression_pannel(self):

        self.progression_panel = ProgressionPanel(
            self.context.config.settings.gui.progression_tree,
            self.action_manager,
            self.context.progression_service,
            self.context.progression_controller,
            self.context.progression_analysis_service,
            self.regex_panel,
            self.context.theme_service
        )
        self.regex_panel.tree = self.progression_panel.progression_tree
        self.progression_panel.update_buttons_state(self.regex_panel.selected_catalogue())
        self.progression_visible = True
        self.addAction(self.action_manager.action("toggle_progression_panel"))

        if self.current_file_path:
            self.context.document_controller.load(
                self.progression_panel.progression_tree,
                self.current_file_path
            )
            self.progression_panel.refresh_ui()

    def init_preview_panel(self):
        self.preview_panel = PreviewPanel(
            self.regex_panel,
            self.progression_panel,
            self.context,
            katex_path=self.context.paths.katex
        )
    
    def apply_current_theme(self):
        if getattr(self, '_applying_theme', False):
            return
        self._applying_theme = True
        try:
            print(f"Applying theme: {self.context.theme_service.get_current_theme_name()}")
            self.context.theme_service.apply(self)
            self.progression_panel.refresh_theme_colors()
            self.document_tab.results_list.on_selection_changed()
            self.preview_panel.refresh_view()
            self.enonce_tab.refresh_preview()
        finally:
            self._applying_theme = False

    def begin_theme_preview(self):
        self.theme_controller.begin_preview()

    def cancel_theme_preview(self):
        self.theme_controller.cancel_preview()

    def commit_theme(self, name):
        self.theme_controller.commit_theme(name)

    def set_theme(self, name):
        self.theme_controller.set_theme(name)

    def build_pdf_zoom_menu(self):
        """Construit le sous-menu permettant de choisir le mode d'adaptation du zoom PDF."""
        pdf_zoom_menu = QMenu("Zoom PDF", self)
        pdf_zoom_group = QActionGroup(self)
        pdf_zoom_group.setExclusive(True)

        current_mode = self.context.session_controller.get_pdf_fit_mode()

        pdf_zoom_modes = [
            ("fit_width", "Adapter à la largeur"),
            ("fit_page", "Adapter à la page entière"),
        ]

        for mode, label in pdf_zoom_modes:
            action = QAction(label, self, checkable=True)
            action.setChecked(current_mode == mode)
            action.triggered.connect(
                lambda checked, mode=mode: self.set_pdf_fit_mode(mode)
            )
            pdf_zoom_group.addAction(action)
            pdf_zoom_menu.addAction(action)

        return pdf_zoom_menu

    def set_pdf_fit_mode(self, mode):
        self.context.session_controller.set_pdf_fit_mode(mode)
        self.document_tab.pdf_viewer.set_fit_mode(mode)

    def init_menu(self):

        menu_bar = QMenuBar(self)

        edit_menu = QMenu("Édition", self)

        theme_menu = QMenu("Thème", self)
        theme_menu.aboutToShow.connect(self.begin_theme_preview)
        theme_menu.aboutToHide.connect(self.cancel_theme_preview)

        open_catalogue_menu = QMenu("Ouvrir un catalogue", self)
        self.catalogue_menu_builder = CatalogueMenuBuilder(
            self.context.catalogue_service,
            self.context.paths.texmf,
            self.context.config
        )
        self.catalogue_menu_builder.populate(open_catalogue_menu)

        progression_menu = QMenu("Progression", self)
        for action_id in [
            "add_custom_item",
            "add_level",
            "add_chapter",
            "add_seance",
            "move_item_up",
            "move_item_down",
            "show_unused_items",
            "toggle_detailed_mode"
        ]:
            action = self.action_manager.action(action_id)
            progression_menu.addAction(action)

        update_menu = QMenu("Mise à jour", self)
        update_menu.addAction(self.action_manager.action("update_code_index"))
        update_menu.addAction(self.action_manager.action("update_data_index"))
        update_menu.addAction(self.action_manager.action("check_database"))
        update_menu.addAction(self.action_manager.action("extract_flash_previews"))
        latexmk_menu = QMenu("Compiler tous les fichiers .tex", self)
        for _type in self.latex_service.types_dict.values():
            latexmk_menu.addAction(
                QAction(
                    f"latexmk - {_type.dir_name}/{_type.tex_name}",
                    self,
                    triggered=lambda _, t=_type: self.latexmk_all_tex_files_for_type(t)
                )
            )
        latexmk_menu.addSeparator()
        latexmk_menu.addAction(self.action_manager.action("latexmk_all_tex_files"))
        update_menu.addMenu(latexmk_menu)

        file_menu = QMenu("Fichier", self)
        file_menu.addAction(self.action_manager.action("load_progression"))
        file_menu.addSeparator()
        file_menu.addAction(self.action_manager.action("save_progression"))
        file_menu.addAction(self.action_manager.action("save_as_progression"))
        file_menu.addSeparator()
        file_menu.addAction(self.action_manager.action("export_progression"))

        self.theme_menu_builder = ThemeMenuBuilder(
            self.context.theme_service,
            self.commit_theme,
            self.set_theme
        )
        self.theme_menu_builder.populate(theme_menu)

        pdf_zoom_menu = self.build_pdf_zoom_menu()

        edit_menu.addMenu(theme_menu)
        edit_menu.addMenu(open_catalogue_menu)
        edit_menu.addMenu(pdf_zoom_menu)
        edit_menu.addSeparator()
        edit_menu.addAction(self.action_manager.action("restore_default_settings"))
        menu_bar.addMenu(file_menu)
        menu_bar.addMenu(edit_menu)
        menu_bar.addMenu(progression_menu)
        menu_bar.addMenu(update_menu)
        self.main_layout.setMenuBar(menu_bar)

    def register_actions(self):
        actions = self.context.config.actions
        for id in actions.model_dump().keys():
            action = getattr(actions, id)
            self.action_manager.register(
                ActionDefinition(
                    id=id,
                    text=action.text,
                    shortcut=action.shortcut,
                    button=action.button,
                    slot=getattr(self, id),
                )
            )

    def open_config_file(self):
        self.context.persistence_service.open_config_file()

    def toggle_progression_panel(self):
        if self.progression_visible:
            self._saved_sizes = self.splitter.sizes()

            self.progression_panel.setVisible(False)

            self.splitter.setSizes([400, 1000, 0])

            self.progression_visible = False

        else:
            self.progression_panel.setVisible(True)

            if hasattr(self, "_saved_sizes"):
                self.splitter.setSizes(self._saved_sizes)
            else:
                self.splitter.setSizes([400, 800, 300])

            self.progression_visible = True


    def update_code_index(self):
        def operation(report):
            paths = self.context.paths
            result = build_code_index(
                paths.code_labels, paths.code_index, paths.texmf,
                self.context.config, logger=report,
            )
            if result:
                return False, "Échec de la mise à jour de l'index des codes."
            return True, "Index des codes mis à jour."

        def reload_index():
            self.context.code_index_data = self.context.code_index_controller.reload_code_index()
            self.update_search()

        DiagnosticDialog("Index des codes", operation, reload_index, self).start()

    def update_data_index(self):
        if self._data_update_running:
            return
        self._data_update_running = True

        def operation(report):
            service = UpdateDataService(self.context, logger=report)
            service.update_data_index()
            return True, f"Index des données mis à jour. Anomalies : {service.errors}."

        def on_success():
            self.environment_service.save()
            self.document_tab.load_data()

        try:
            DiagnosticDialog("Index des données", operation, on_success, self).start()
        finally:
            self._data_update_running = False

    def auto_update_data_index(self):
        """Lance la mise à jour des données si la machine ou le disque racine a changé."""
        try:
            needed = self.environment_service.update_needed()
        except Exception:
            logger.exception("Détection de l'environnement impossible")
            return
        if needed:
            self.update_data_index()

    def check_database(self):
        def operation(report):
            service = CheckDatabaseService(
                self.context.config.settings, self.context.paths.latex, logger=report
            )
            service.check_database()
            return True, f"Vérification terminée. Anomalies restantes : {service.database_errors}."

        DiagnosticDialog("Vérification de la base", operation, parent=self).start()
    
    def extract_flash_previews(self):
        self.extract_flash_preview_service.update_previews()
    
    def update_flash_previews(self):
        self.extract_flash_preview_service.update_previews()

    def latexmk_all_tex_files_for_type(self, _type):
        thread = self.latex_service.latexmk_all_tex_files_for_type(_type)
        if thread:
            self._start_compilation_thread(thread)

    def latexmk_all_tex_files(self):
        thread = self.latex_service.latexmk_all_tex_files()
        if thread:
            self._start_compilation_thread(thread)

    def _start_compilation_thread(self, thread):
        self._latex_thread = thread
        self._compilation_progress = QProgressDialog(
            "Compilation LaTeX en cours...", "Annuler", 0, 0, self
        )
        self._compilation_progress.setWindowTitle("Compilation LaTeX")
        self._compilation_progress.setMinimumDuration(0)
        self._compilation_progress.setAutoClose(False)
        self._compilation_progress.canceled.connect(thread.request_stop)
        thread.compilation_started.connect(
            lambda name: self._compilation_progress.setLabelText(f"Compilation : {name}")
        )
        thread.progress.connect(self._on_compilation_progress)
        thread.compilation_finished.connect(
            lambda name, success: logger.info(f"{'OK' if success else 'FAIL'} - {name}")
        )
        thread.all_finished.connect(self._on_all_compilations_finished)
        thread.start()
        self._compilation_progress.show()

    def _on_compilation_progress(self, done, total):
        self._compilation_progress.setMaximum(total)
        self._compilation_progress.setValue(done)

    def _on_all_compilations_finished(self):
        self._compilation_progress.close()
        QMessageBox.information(self, "Info", "Toutes les compilations LaTeX sont terminées.")

    def open_catalogue(self, name):
        catalogue = self.context.catalogue_service.get_catalogue_from_name(name)
        if catalogue:
            self.context.catalogue_service.open_catalogue(catalogue.name)
        else:
            QMessageBox.warning(
                self,
                "Warning",
                f"Catalogue '{name}' not found."
            )
    def add_custom_item(self):
        self.progression_panel.add_custom_item()
        self.update_search()

    def add_level(self):
        self.progression_panel.add_level()
    
    def add_chapter(self):
        self.progression_panel.add_chapter()
    
    def add_seance(self):
        self.progression_panel.add_seance()

    def add_selected_item(self):
        self.progression_panel.add_selected_item()
        self.update_search()

    def delete_selected_branch(self):
        self.progression_panel.delete_selected_branch()
        self.update_search()

    def copy_item(self):
        self.progression_panel.copy_item()
        self.update_search()

    def cut_item(self):
        self.progression_panel.cut_item()
        self.update_search()

    def paste_item(self):
        self.progression_panel.paste_item()
        self.update_search()

    def move_item_up(self):
        self.progression_panel.move_item_up()

    def move_item_down(self):
        self.progression_panel.move_item_down()

    def toggle_detailed_mode(self):
        self.progression_panel.toggle_detailed_mode()

    def show_unused_items(self):
        unused = self.get_unused_entries()
        self.unused_items_dialog = UnusedItemsDialog(unused, self.context.config)
        self.unused_items_dialog.exec()
        self.context.session_controller.init_save_unused_items_dialog_settings()

    def get_unused_entries(self):
        return self.context.progression_analysis_service.get_unused_entries(
            self.progression_panel.progression_tree,
            self.regex_panel.selected_catalogue()
        )

    def on_progression_item_selected(self, item):
        if item is None:
            return
        entry_id = item.data(0, Qt.UserRole)
        if not entry_id:
            return
        entry = self.context.catalogue_service.get_entry_by_id(entry_id)
        if entry is None:
            return
        self.preview_panel.show_progression_item(entry)

    def catalogue_changed(self):
        self.update_search()
        catalogue_ = self.regex_panel.selected_catalogue()
        self.progression_panel.update_buttons_state(catalogue_)
        self.context.session_controller.set_catalogue(catalogue_.name)

    def type_changed(self):
        self.regex_panel.update_search()
        type_text = self.regex_panel.type_combo.currentText()
        self.context.session_controller.set_type(type_text)

    def update_search(self):

        restore = True
        list_widget = self.regex_panel.list_widget
        item = list_widget.currentItem()
        if item is None:
            restore = False
        else:
            entry = item.data(Qt.UserRole)

        self.regex_panel.update_type_filter()
        self.regex_panel.update_search()
        list_widget = self.regex_panel.list_widget

        if restore:
            for i in range(list_widget .count()):
                item = list_widget.item(i)
                if item.data(Qt.UserRole) == entry:
                    list_widget.setCurrentItem(item)
                    break
        
        self.preview_panel.refresh_view()

    def on_progression_changed(self):
        self.progression_panel.refresh_ui()
        self.update_search()

    def undo(self):
        self.context.progression_controller.undo(
            self.progression_panel.progression_tree,
            refresh_callback=self.on_progression_changed
        )
    
    def redo(self):
        self.context.progression_controller.redo(
            self.progression_panel.progression_tree,
            refresh_callback=self.on_progression_changed
        )

    def load_progression(self):

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Charger une progression",
            str(self.context.session_controller.get_progression_dir()),
            "JSON (*.json)"
        )

        if not filename:
            return

        if self.context.document_controller.load(
            self.progression_panel.progression_tree,
            filename,
        ):
            self.progression_panel.refresh_ui()
            self.preview_panel.refresh_view()
            self.context.session_controller.set_current_file(filename)
            self.reload_window_title()

    def save_progression(self):

        if not self.context.document_controller.has_file or not self.context.document_controller.current_file.exists():
            return self.save_as_progression()

        self.context.document_controller.save(
            self.progression_panel.progression_tree
        )
        self.context.session_controller.commit_gui_settings()

        QMessageBox.information(
            self,
            "Info",
            f"File saved at {self.context.document_controller.current_file}",
        )
    
        self.reload_window_title()

    def save_as_progression(self):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Sauvegarder la progression",
            str(self.context.session_controller.get_progression_dir()),
            "JSON Files (*.json);;All Files (*)",
        )

        if not filename:
            return

        self.context.document_controller.save_as(
            self.progression_panel.progression_tree,
            filename,
        )
        self.context.session_controller.set_current_file(filename)
        self.reload_window_title()

    def export_progression(self):

        if not self.context.document_controller.has_file:
            QMessageBox.warning(
                self,
                "Warning",
                "Please save the progression before exporting.",
            )
            return

        result = self.context.document_controller.export(
            self.progression_panel.progression_tree,
            self.regex_panel.selected_catalogue().name,
        )

        if result != 0:
            QMessageBox.warning(
                self,
                "Warning",
                "Failed to export progression.",
            )
            return

        QMessageBox.information(
            self,
            "Info",
            f"Progression successfully exported",
        )

    def _schedule_save_gui_settings(self):
        """Schedule a debounced save of GUI settings (window size, splitter size)."""
        self._save_gui_settings_timer.stop()
        self._save_gui_settings_timer.start(500)  # 500ms debounce

    def restore_default_settings(self):
        """Restore default settings and reload configuration."""
        reply = QMessageBox.question(
            self,
            "Restaurer les paramètres par défaut",
            "Êtes-vous sûr de vouloir restaurer tous les paramètres par défaut ?\nCette action ne peut pas être annulée.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            self.context.persistence_service.restore_default_settings()
            self.document_tab.cancel_pending_filter_save()
            self.context.config = self.context.persistence_service.load_config()
            self.document_tab.restore_filter_settings()
            
            QMessageBox.information(
                self,
                "Succès",
                "Les paramètres par défaut ont été restaurés.\nVeuillez redémarrer l'application pour voir les changements."
            )
            self.save_at_close = False
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Erreur",
                f"Erreur lors de la restauration des paramètres par défaut:\n{str(e)}"
            )

    def _save_gui_settings_debounced(self):
        """Save GUI settings after debounce delay."""
        try:
            self.context.session_controller.init_save_main_window_settings(save=False)
            self.context.session_controller.init_save_splitter_settings(save=False)
            self.context.persistence_service.save_config(self.context.config)
            logger.info("GUI settings saved (debounced)")
        except Exception as e:
            logger.error(f"Error saving GUI settings: {e}")

    def resizeEvent(self, event: QResizeEvent):
        """Handle window resize event - schedule debounced save of window size."""
        super().resizeEvent(event)
        self._schedule_save_gui_settings()

    def closeEvent(self, event: QCloseEvent):
        """Handle window close event - save all GUI settings before closing."""
        self.document_tab.flush_pending_filter_save()
        if not self.save_at_close:
            return
        try:
            self.context.session_controller.commit_gui_settings()
            logger.info("GUI settings saved on window close")
        except Exception as e:
            logger.error(f"Error saving GUI settings on close: {e}")
        super().closeEvent(event)