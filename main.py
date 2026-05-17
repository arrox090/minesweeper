from dataclasses import dataclass
import sys
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QGridLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QWidget,
    QLayout,
)
from typing import List
from core.board import Board
from core.tiles import EmptyTile, Tile, NumberTile, MineTile


"""
app: main screen (choose gamemode etc.), game screen (play sudoku)
cell: bomb, count, empty?
"""


class MineButton(QPushButton):
    right_clicked = Signal()

    def __init__(self, tile_x: int, tile_y: int) -> None:
        super().__init__()
        self.tile_position = Tile(tile_x, tile_y)

        # Wymuszenie idealnego kwadratu dla przycisku
        self.setFixedSize(QSize(40, 40))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit()

        elif event.button() == Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.row_count: int = 9
        self.column_count: int = 9
        self.mine_count: int = 10

        self.board = Board(self.row_count, self.column_count, self.mine_count)

        main_view = QWidget()
        main_layout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        main_layout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        game_view = QWidget()
        game_layout = QGridLayout()
        game_layout.setHorizontalSpacing(0)
        game_layout.setVerticalSpacing(0)

        self.tile_buttons: List[List[MineButton]] = []
        for y in range(self.row_count):
            self.tile_buttons.append([])
            for x in range(self.column_count):
                button = MineButton(x, y)
                button.clicked.connect(self.tile_clicked)
                button.right_clicked.connect(self.tile_right_clicked)
                game_layout.addWidget(button, y, x)
                self.tile_buttons[y].append(button)

        main_layout.addWidget(game_view)
        game_view.setLayout(game_layout)
        main_view.setLayout(main_layout)

        self.setCentralWidget(main_view)

    def tile_clicked(self):
        button: MineButton = self.sender()

        tiles_to_reveal, player_lost = self.board.handle_click(button.tile_position)
        if player_lost:
            pass

        for tile in tiles_to_reveal:
            button = self.tile_buttons[tile.y][tile.x]
            button.setChecked(True)
            button.setEnabled(False)

            if isinstance(tile, EmptyTile):
                button.setStyleSheet(
                    "background-color: #d1d1d1; border: 1px solid #999;"
                )
            if isinstance(tile, NumberTile):
                button.setStyleSheet(
                    "background-color: #505050; border: 1px solid #999;"
                )
                button.setText(str(tile.value))
            elif isinstance(tile, MineTile):
                button.setStyleSheet("background-color: #ff4d4d; color: white;")
                button.setText("💣")

    def tile_right_clicked(self):
        # Jesli plansza nie zostala jeszcze wygenerowana (gracz nie odkryl zadnego pola)
        # to ignorujemy oflagowanie pola
        if not self.board.is_generated:
            return

        button: MineButton = self.sender()

        is_flagged: bool = self.board.toggle_flag(button.tile_position)

        if is_flagged:
            button.setText("🚩")
            button.setStyleSheet("color: red; font-weight: bold;")
        else:
            button.setText("")
            button.setStyleSheet("")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    app.exec()
