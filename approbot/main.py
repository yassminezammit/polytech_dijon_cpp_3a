# main.py — Point d'entrée de l'application

import sys
from PyQt6.QtWidgets import QApplication
from ui_window import AppRobotWindow


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    win = AppRobotWindow()
    win.show()
    sys.exit(app.exec())