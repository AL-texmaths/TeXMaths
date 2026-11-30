import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from assistant.gui.main_window import MainWindow
from assistant.utils.resolve import check_project_layout
from assistant.app.logger import logger


BASE_DIR = Path(__file__).resolve().parent
check_project_layout(BASE_DIR)
app = QApplication(sys.argv)
app.setWindowIcon(QIcon("assistant_icon.png"))
w = MainWindow()
w.show()
logger.info("starting application")
sys.exit(app.exec())