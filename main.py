import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QGridLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QWidget,
)


"""
app: main screen (choose gamemode etc.), game screen (play sudoku)
cell: bomb, count, empty?
"""


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        main_view = QWidget()
        main_layout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        game_view = QWidget()
        game_layout = QGridLayout()
        game_layout.setHorizontalSpacing(0)
        game_layout.setVerticalSpacing(0)

        for i in range(10):
            for j in range(20):
                game_layout.addWidget(QPushButton("X"), j, i)

        main_layout.addWidget(game_view)
        game_view.setLayout(game_layout)
        main_view.setLayout(main_layout)

        self.setCentralWidget(main_view)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    app.exec()
    # board = Board(5, 10, 3)
