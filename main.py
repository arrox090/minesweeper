import sys
from PySide6.QtWidgets import (
    QApplication,
)
from ui.main_window import MainWindow


# TODO: logging?
# TODO: Add ai flag all mines?
# TODO: disable ai buttons until first reveal?
# TODO: auto solve?
# TODO: hidden tile hover


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    app.exec()
