import sys
from PySide6.QtWidgets import QApplication
from gui.main_window import LauncherWindow
from core.config import Config

if __name__ == "__main__":
    app = QApplication(sys.argv)
    config = Config()
    window = LauncherWindow(config)
    window.show()
    sys.exit(app.exec())