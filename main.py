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
from typing import List
from core.board import Board


"""
app: main screen (choose gamemode etc.), game screen (play sudoku)
cell: bomb, count, empty?
"""


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.tile_buttons: List[List[QPushButton]] = []
        self.row_count: int = 9
        self.column_count: int = 9
        self.mine_count: int = 10

        main_view = QWidget()
        main_layout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        game_view = QWidget()
        game_layout = QGridLayout()
        game_layout.setHorizontalSpacing(0)
        game_layout.setVerticalSpacing(0)

        for y in range(self.row_count):
            self.tile_buttons.append([])
            for x in range(self.column_count):
                button = QPushButton()
                game_layout.addWidget(button, y, x)
                self.tile_buttons[y].append(button)

        main_layout.addWidget(game_view)
        game_view.setLayout(game_layout)
        main_view.setLayout(main_layout)

        self.setCentralWidget(main_view)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    app.exec()
    # board = Board(row_count=9, column_count=12, mine_count=3)
