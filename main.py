import sys
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtWidgets import (
    QMessageBox,
    QApplication,
    QBoxLayout,
    QGridLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QWidget,
    QLayout,
)
from typing import List, Optional, Set
from core.ai import MinesweeperAI
from core.board import Board
from core.constants import BoardSize, GameState
from core.leaderboard import Leaderboard
from core.tiles import EmptyTile, NumberTile, TilePosition, Tile
from ui.styles import TILE_STYLES


# TODO: make most private, logging?
# TODO: Add ai flag all mines?
# TODO: disable ai buttons until first reveal
class MineButton(QPushButton):
    right_clicked = Signal()

    def __init__(self, tile_x: int, tile_y: int) -> None:
        super().__init__()
        self.tile_position = TilePosition(tile_x, tile_y)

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

        # TODO: create menu so those are not hard coded
        self.board_size = BoardSize.BEGINNER
        self.username = "Unknown"
        self.row_count: int = 9
        self.column_count: int = 9
        self.mine_count: int = 10

        # TODO: count time actually
        self.time = 0

        self.board: Optional[Board] = None
        self.ai: Optional[MinesweeperAI] = None
        self.leaderboard = Leaderboard()

        main_view = QWidget()
        main_layout = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        main_layout.setSizeConstraint(QLayout.SizeConstraint.SetFixedSize)

        game_view = QWidget()
        self.game_layout = QGridLayout()
        self.game_layout.setHorizontalSpacing(0)
        self.game_layout.setVerticalSpacing(0)

        self.tile_buttons: List[List[MineButton]] = []

        utility_view = QWidget()
        utility_layout = QGridLayout()
        ai_safe_move_button = QPushButton("AI Safe Move")
        ai_safe_move_button.clicked.connect(self._ai_make_safe_move)
        utility_layout.addWidget(ai_safe_move_button)
        ai_safe_move_button = QPushButton("AI Flag Mine")
        ai_safe_move_button.clicked.connect(self._ai_flag_mine)
        utility_layout.addWidget(ai_safe_move_button)

        main_layout.addWidget(game_view)
        main_layout.addWidget(utility_view)
        game_view.setLayout(self.game_layout)
        utility_view.setLayout(utility_layout)
        main_view.setLayout(main_layout)

        self.setCentralWidget(main_view)

        self._start_game()

    def _ai_make_safe_move(self):
        assert self.ai is not None, (
            "AI Make Safe Move triggered without an active board"
        )

        safe_move: Optional[TilePosition] = self.ai.make_safe_move()
        if safe_move is not None:
            self.tile_clicked(self.tile_buttons[safe_move.y][safe_move.x])

    def _ai_flag_mine(self):
        assert self.board is not None and self.ai is not None, (
            "AI Flag Mine triggered without an active board"
        )
        mine: Optional[TilePosition] = self.ai.flag_mine(self.board.flagged_mines)
        if mine is not None:
            self.tile_right_clicked(self.tile_buttons[mine.y][mine.x])

    def _start_game(self) -> None:
        """Buduje nowa plansze i interfejs."""
        self.board = Board(self.row_count, self.column_count, self.mine_count)
        self.ai = MinesweeperAI(self.row_count, self.column_count, self.mine_count)

        for y in range(self.row_count):
            self.tile_buttons.append([])
            for x in range(self.column_count):
                button = MineButton(x, y)
                button.clicked.connect(lambda _, b=button: self.tile_clicked(b))
                button.right_clicked.connect(
                    lambda _, b=button: self.tile_right_clicked(b)
                )
                self.game_layout.addWidget(button, y, x)
                self.tile_buttons[y].append(button)

    def tile_clicked(self, button: MineButton) -> None:
        assert self.board is not None and self.ai is not None, (
            "Left-click triggered without an active board"
        )

        tiles_to_reveal = self.board.handle_click(button.tile_position)

        for tile in tiles_to_reveal:
            if isinstance(tile, NumberTile):
                self.ai.add_knowledge(TilePosition(tile.x, tile.y), tile.value)
            elif isinstance(tile, EmptyTile):
                self.ai.add_knowledge(TilePosition(tile.x, tile.y), 0)

            self._reveal_tile_visually(tile)

        if self.board.state != GameState.ONGOING:
            if self.board.state == GameState.LOST:
                for mine in self.board.all_mines:
                    self._reveal_tile_visually(mine)

            dialog = QMessageBox(self)
            dialog.setWindowTitle("Game Over")

            if self.board.state == GameState.WON:
                dialog.setText("Congratulations! You cleared the minefield!")
                # self.leaderboard.add_entry(
                #     self.board_size,
                #     LeaderboardEntry(self.username, self.mine_count, time),
                # )
            else:
                dialog.setText("Boom! You hit a mine.")

            play_again_btn = dialog.addButton(
                "Play Again", QMessageBox.ButtonRole.AcceptRole
            )
            exit_btn = dialog.addButton("Exit", QMessageBox.ButtonRole.RejectRole)
            # TODO: add go back to menu

            dialog.exec()

            if dialog.clickedButton() == play_again_btn:
                self.restart_game()
            else:
                self.close()

    def _reveal_tile_visually(self, tile: Tile) -> None:
        button = self.tile_buttons[tile.y][tile.x]
        button.setChecked(True)
        button.setEnabled(False)

        # OPTIONALLY
        # button.clicked.disconnect()
        # button.right_clicked.disconnect()

        button.setStyleSheet(TILE_STYLES.get(type(tile).__name__, ""))
        button.setText(tile.get_display_value())

    def restart_game(self) -> None:
        self.tile_buttons.clear()

        while self.game_layout.count():
            item = self.game_layout.takeAt(0)
            widget = item.widget()  # type: ignore
            if widget is not None:
                widget.deleteLater()

        self._start_game()

    def tile_right_clicked(self, button: MineButton) -> None:
        assert self.board is not None, "Right-click triggered without an active board"

        # Jesli plansza nie zostala jeszcze wygenerowana (gracz nie odkryl zadnego pola)
        # to ignorujemy oflagowanie pola
        if not self.board.is_generated:
            return

        is_flagged: Optional[bool] = self.board.toggle_flag(button.tile_position)
        if is_flagged is None:
            print("Tried to toggle flag after game finished!")
            return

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
