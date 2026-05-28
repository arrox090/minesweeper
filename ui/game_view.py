from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtCore import QObject, QThread, QTimer, Qt, QSize, Signal
from shiboken6 import isValid
from core.leaderboard import Leaderboard, LeaderboardEntry
from core.tiles import EmptyTile, MineTile, NumberTile, Tile, TilePosition
from typing import List, Optional
from core.board import Board
from core.ai import MinesweeperAI
from core.constants import Difficulty, GameState
from ui.styles import TILE_STYLES, get_number_style, get_probability_style, COLORS


class AIWorker(QObject):
    finished = Signal()

    def __init__(self, ai: MinesweeperAI) -> None:
        super().__init__()
        self._ai = ai

    def run(self) -> None:
        self._ai.calculate_probabilities()
        self.finished.emit()


class MineButton(QPushButton):
    right_clicked = Signal()

    def __init__(self, tile_x: int, tile_y: int) -> None:
        super().__init__()
        self._tile_position = TilePosition(tile_x, tile_y)

        # Wymuszenie idealnego kwadratu dla przycisku
        # TODO: set fixed ration instead of size somehow?
        self.setMinimumSize(QSize(20, 20))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(TILE_STYLES["HiddenTile"])

    def heightForWidth(self, width: int) -> int:
        return width

    def sizeHint(self) -> QSize:
        return QSize(40, 40)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit()
        elif event.button() == Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)

    def set_probability(self, prob: float) -> None:
        self.setText(f"{int(prob * 100)}%")
        self.setStyleSheet(get_probability_style(prob))

    def reset_visuals(self, is_flagged: bool = False) -> None:
        if is_flagged:
            self.setText("🚩")
            self.setStyleSheet(TILE_STYLES["FlaggedTile"])
        else:
            self.setText("")
            self.setStyleSheet(TILE_STYLES["HiddenTile"])

    @property
    def tile_position(self) -> TilePosition:
        return self._tile_position


class GameView(QWidget):
    return_to_menu_requested = Signal()

    def __init__(
        self,
        difficulty: Difficulty,
        row_count: int,
        column_count: int,
        mine_count: int,
        player_name: str,
        advanced_ai: bool,
        leaderboard: Leaderboard,
    ) -> None:
        super().__init__()

        self._difficulty: Difficulty = difficulty
        self._row_count: int = row_count
        self._column_count: int = column_count
        self._mine_count: int = mine_count
        self._player_name: str = player_name or "Unknown"

        self._elapsed_time = 0
        self._timer = QTimer()
        self._timer.timeout.connect(self._update_time)

        self._board: Optional[Board] = None
        self._ai: Optional[MinesweeperAI] = None
        self._ai_thread: Optional[QThread] = None
        self._ai_worker: Optional[AIWorker] = None
        self._probability_map_visible: bool = False
        self._advanced_ai: bool = advanced_ai
        self._leaderboard: Leaderboard = leaderboard

        self._tile_buttons: List[List[MineButton]] = []

        self._setup_ui()

        self._start_game()

    def _setup_ui(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setStretch(0, 4)
        main_layout.setStretch(1, 1)

        # LEFT
        gameplay_view = QWidget()
        gameplay_layout = QVBoxLayout(gameplay_view)

        self._game_board_layout = QGridLayout()
        self._game_board_layout.setHorizontalSpacing(1)
        self._game_board_layout.setVerticalSpacing(1)

        # Container to center the grid and allow it to expand
        board_container = QWidget()
        board_container.setLayout(self._game_board_layout)
        gameplay_layout.addWidget(
            board_container, alignment=Qt.AlignmentFlag.AlignCenter
        )

        utility_layout = QHBoxLayout()

        ai_safe_move_button = QPushButton("AI Safe Move")
        ai_safe_move_button.clicked.connect(self._ai_make_safe_move)
        utility_layout.addWidget(ai_safe_move_button)

        ai_flag_mine_button = QPushButton("AI Flag Mine")
        ai_flag_mine_button.clicked.connect(self._ai_flag_mine)
        utility_layout.addWidget(ai_flag_mine_button)

        if self._advanced_ai:
            self._ai_toggle_probability_map_button = QPushButton(
                "AI Toggle Probability Map"
            )
            self._ai_toggle_probability_map_button.clicked.connect(
                self._ai_toggle_probability_map
            )
            utility_layout.addWidget(self._ai_toggle_probability_map_button)
            self._ai_toggle_probability_map_button.setDisabled(True)

        gameplay_layout.addLayout(utility_layout)

        # RIGHT
        dashboard_view = QWidget()
        dashboard_layout = QVBoxLayout(dashboard_view)
        dashboard_layout.setContentsMargins(10, 20, 10, 10)
        dashboard_layout.setSpacing(15)

        player_name_label = QLabel(
            f"Player: {self._player_name}", alignment=Qt.AlignmentFlag.AlignCenter
        )
        player_name_label.setObjectName("DashboardLabel")
        dashboard_layout.addWidget(player_name_label)

        self._time_elapsed_label = QLabel(
            "Time Elapsed: 0:00", alignment=Qt.AlignmentFlag.AlignCenter
        )
        self._time_elapsed_label.setObjectName("DashboardLabel")
        dashboard_layout.addWidget(self._time_elapsed_label)

        self._mines_left_label = QLabel(
            f"Mines Left: {self._mine_count}", alignment=Qt.AlignmentFlag.AlignCenter
        )
        self._mines_left_label.setObjectName("DashboardLabel")
        dashboard_layout.addWidget(self._mines_left_label)

        self._restart_button = QPushButton("Restart")
        self._restart_button.clicked.connect(self._restart_game_confirm)
        dashboard_layout.addWidget(self._restart_button)
        self._restart_button.setDisabled(True)

        menu_button = QPushButton("Menu")
        menu_button.clicked.connect(self._return_to_menu)
        dashboard_layout.addWidget(menu_button)

        # Spacer at the bottom keeps everything above it pushed to the top
        dashboard_layout.addStretch(1)

        main_layout.addWidget(gameplay_view, stretch=4)
        main_layout.addWidget(dashboard_view, stretch=1)

    def _return_to_menu(self) -> None:
        if self._board is not None and not self._board.is_generated:
            self.return_to_menu_requested.emit()
        else:
            dialog = QMessageBox(self)
            dialog.setWindowTitle("Return To Menu")
            dialog.setText(
                "Are you sure you want to go back to menu? Your game progress will be lost"
            )

            yes_button = dialog.addButton("Yes", QMessageBox.ButtonRole.AcceptRole)
            dialog.addButton("No", QMessageBox.ButtonRole.RejectRole)

            dialog.exec()

            if dialog.clickedButton() == yes_button:
                self.return_to_menu_requested.emit()

    def _restart_game_confirm(self) -> None:
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Restart Game")
        dialog.setText(
            "Are you sure you want to go restart? Your game progress will be lost"
        )

        yes_button = dialog.addButton("Yes", QMessageBox.ButtonRole.AcceptRole)
        dialog.addButton("No", QMessageBox.ButtonRole.RejectRole)

        dialog.exec()

        if dialog.clickedButton() == yes_button:
            self._restart_game()

    def _update_time(self) -> None:
        self._elapsed_time += 1
        self._time_elapsed_label.setText(
            f"Time Elapsed: {self._elapsed_time // 60}:{self._elapsed_time % 60:02d}"
        )

    def _start_game(self) -> None:
        """Buduje nowa plansze i interfejs."""
        self._board = Board(self._row_count, self._column_count, self._mine_count)
        self._ai = MinesweeperAI(
            self._row_count, self._column_count, self._mine_count, self._advanced_ai
        )

        for y in range(self._row_count):
            self._tile_buttons.append([])
            for x in range(self._column_count):
                button = MineButton(x, y)
                button.clicked.connect(lambda _, b=button: self._tile_clicked(b))
                button.right_clicked.connect(
                    lambda b=button: self._tile_right_clicked(b)
                )
                self._game_board_layout.addWidget(button, y, x)
                self._tile_buttons[y].append(button)

    def _restart_game(self) -> None:
        if self._advanced_ai:
            self._ai_toggle_probability_map_button.setDisabled(True)

        self._tile_buttons.clear()

        self._elapsed_time = 0
        self._time_elapsed_label.setText("Time Elapsed: 0:00")

        self._mines_left_label.setText(f"Mines Left: {self._mine_count}")

        while self._game_board_layout.count():
            item = self._game_board_layout.takeAt(0)
            widget = item.widget()  # type: ignore
            if widget is not None:
                widget.deleteLater()

        self._start_game()

    def _handle_game_over(self) -> None:
        assert self._board is not None, "Game Over but no board yet"

        self._timer.stop()

        if self._board.state == GameState.LOST:
            for mine in self._board.all_mines:
                self._reveal_tile_visually(mine)

        dialog = QMessageBox(self)
        dialog.setWindowTitle("Game Over")

        if self._board.state == GameState.WON:
            for mine in self._board.all_mines:
                self._show_flag(mine)
                self._mines_left_label.setText("Mines Left: 0")

            dialog.setText("Congratulations! You cleared the minefield!")
            self._leaderboard.add_entry(
                self._difficulty,
                LeaderboardEntry(
                    self._player_name, self._mine_count, self._elapsed_time
                ),
            )
        else:
            dialog.setText("Boom! You hit a mine.")

        play_again_button = dialog.addButton(
            "Play Again", QMessageBox.ButtonRole.AcceptRole
        )
        return_to_menu = dialog.addButton("Menu", QMessageBox.ButtonRole.AcceptRole)
        dialog.addButton("Exit", QMessageBox.ButtonRole.RejectRole)

        dialog.exec()

        if dialog.clickedButton() == play_again_button:
            self._restart_game()
        elif dialog.clickedButton() == return_to_menu:
            self.return_to_menu_requested.emit()
        else:
            QApplication.instance().quit()  # type: ignore

    def _tile_clicked(self, button: MineButton) -> None:
        assert self._board is not None and self._ai is not None, (
            "Left-click triggered without an active board"
        )

        if self._advanced_ai:
            self._ai_hide_probability_map()
            self._ai_toggle_probability_map_button.setDisabled(True)

        if not self._board.is_generated:
            # 1000ms -> 1s
            self._timer.start(1000)
            self._restart_button.setEnabled(True)

        tiles_to_reveal = self._board.handle_click(button.tile_position)

        if (
            self._advanced_ai
            and self._ai_thread is not None
            and isValid(self._ai_thread)
            and self._ai_thread.isRunning()
        ):
            self._ai.request_probability_calculations_stop()
            self._ai_thread.quit()
            self._ai_thread.wait()

        for tile in tiles_to_reveal:
            if isinstance(tile, NumberTile):
                self._ai.add_knowledge(TilePosition(tile.x, tile.y), tile.value)
            elif isinstance(tile, EmptyTile):
                self._ai.add_knowledge(TilePosition(tile.x, tile.y), 0)
            self._reveal_tile_visually(tile)

        if self._advanced_ai:
            self._ai_calculate_probability_map()

        if self._board.state != GameState.ONGOING:
            self._handle_game_over()

    def _tile_right_clicked(self, button: MineButton) -> None:
        assert self._board is not None, "Right-click triggered without an active board"

        if not self._board.is_generated:
            return

        is_flagged: Optional[bool] = self._board.toggle_flag(button.tile_position)
        if is_flagged is None:
            print("Tried to toggle flag after game ended")
            return

        button.reset_visuals(is_flagged)

        self._mines_left_label.setText(
            f"Mines Left: {self._mine_count - len(self._board.flagged_positions)}"
        )

    def _show_flag(self, tile: MineTile) -> None:
        button = self._tile_buttons[tile.y][tile.x]
        button.reset_visuals(True)

    def _reveal_tile_visually(self, tile: Tile) -> None:
        button = self._tile_buttons[tile.y][tile.x]
        button.setChecked(True)
        button.setEnabled(False)

        if isinstance(tile, NumberTile):
            button.setStyleSheet(get_number_style(tile.value))
        else:
            button.setStyleSheet(TILE_STYLES.get(type(tile).__name__, ""))

        button.setText(tile.get_display_value())

    def _ai_make_safe_move(self) -> None:
        assert self._ai is not None, (
            "AI Make Safe Move triggered without an active board"
        )

        safe_move: Optional[TilePosition] = self._ai.get_safe()
        if safe_move is not None:
            self._tile_clicked(self._tile_buttons[safe_move.y][safe_move.x])

    def _ai_flag_mine(self) -> None:
        assert self._board is not None and self._ai is not None, (
            "AI Flag Mine triggered without an active board"
        )
        mine: Optional[TilePosition] = self._ai.get_mine(self._board.flagged_positions)
        if mine is not None:
            self._tile_right_clicked(self._tile_buttons[mine.y][mine.x])

    def _ai_toggle_probability_map(self) -> None:
        if not self._probability_map_visible:
            self._ai_show_probability_map()
        else:
            self._ai_hide_probability_map()

        self._probability_map_visible = not self._probability_map_visible

    def _ai_show_probability_map(self) -> None:
        assert self._ai is not None, (
            "AI Toggle Probability Map triggered without an active board"
        )

        for row in self._tile_buttons:
            for button in row:
                if button.isEnabled() and button.text() != "🚩":
                    prob = 0.0
                    if button.tile_position in self._ai.probability_map:
                        prob = self._ai.probability_map[button.tile_position]
                    elif button.tile_position in self._ai.safes:
                        prob = 0.0
                    elif button.tile_position in self._ai.mines:
                        prob = 1.0
                    else:
                        prob = self._ai.dark_tile_mine_probability

                    button.set_probability(prob)

    def _ai_hide_probability_map(self) -> None:
        for row in self._tile_buttons:
            for button in row:
                if button.isEnabled():
                    button.reset_visuals(button.text() == "🚩")

    def _on_ai_probability_calculation_finish(self) -> None:
        if self._probability_map_visible:
            self._ai_show_probability_map()
        self._ai_toggle_probability_map_button.setDisabled(False)

    def _ai_calculate_probability_map(self) -> None:
        assert self._ai is not None, (
            "AI Calculate Probability Map triggered without an active board"
        )

        self._ai_worker = AIWorker(self._ai)
        self._ai_thread = QThread()
        self._ai_worker.moveToThread(self._ai_thread)

        self._ai_thread.started.connect(self._ai_worker.run)
        self._ai_worker.finished.connect(self._on_ai_probability_calculation_finish)
        self._ai_worker.finished.connect(self._ai_thread.quit)
        self._ai_worker.finished.connect(self._ai_worker.deleteLater)
        self._ai_thread.finished.connect(self._ai_thread.deleteLater)

        self._ai_thread.start()
        self._ai_worker.finished.connect(self._ai_worker.deleteLater)
        self._ai_thread.finished.connect(self._ai_thread.deleteLater)

        self._ai_thread.start()
