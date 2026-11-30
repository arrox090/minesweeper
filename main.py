import sys

import pytest
from PySide6.QtWidgets import (
    QApplication,
)

from ui.main_window import MainWindow

if __name__ == "__main__":
    # Uruchomienie testow jednostkowych przed startem aplikacji
    try:
        pytest.main(["-q"])
    except Exception as e:
        print(f"Tests failed to run: {e}")

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    app.exec()
