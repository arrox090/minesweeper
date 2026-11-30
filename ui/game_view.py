from collections.abc import Callable

from PySide6.QtCore import QObject, QRect, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayoutItem,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from shiboken6 import isValid

from core.ai import MinesweeperAI
from core.board import Board
from core.constants import Difficulty, GameState
from core.leaderboard import Leaderboard, LeaderboardEntry
from core.tiles import EmptyTile, MineTile, NumberTile, Tile, TilePosition
from ui.styles import get_number_color_style, get_probability_color_style


class AIWorker(QObject):
    finished = Signal(
        int
    )  # Signal z identyfikatorem obliczen, aby uniknac konfliktow watkow

    def __init__(self, ai: MinesweeperAI, calculation_id: int) -> None:
        super().__init__()
        self._ai = ai
        self._calculation_id = calculation_id

    def run(self) -> None:
        self._ai.calculate_probabilities()
        self.finished.emit(self._calculation_id)


class TileButton(QPushButton):
    right_clicked = Signal()

    def __init__(self, tile_x: int, tile_y: int) -> None:
        super().__init__()
        self._tile_position = TilePosition(tile_x, tile_y)
        self._current_probability: float | None = None

        self.setProperty("type", "Hidden")

    def set_probability(self, probability: float | None) -> None:
        self._current_probability = probability
        self._refresh_visuals()

    def reset_visuals(self, is_flagged: bool = False) -> None:
        self.setProperty("is_percentage", False)

        if is_flagged:
            self.setText("🚩")
            self.setProperty("type", "Flagged")
        else:
            self.setProperty("type", "Hidden")
            self._refresh_visuals(clear_text=True)
        self.style().polish(self)

    def _refresh_visuals(self, clear_text: bool = False) -> None:
        is_hidden: bool = self.property("type") == "Hidden"
        if is_hidden and self._current_probability is not None:
            self.setProperty("is_percentage", True)
            self.setText(f"{self._current_probability:.0%}")
            self.setStyleSheet(get_probability_color_style(self._current_probability))
        else:
            self.setProperty("is_percentage", False)
            if clear_text:
                self.setText("")
            self.setStyleSheet("")
        self.style().polish(self)

    def pulse(self) -> None:
        self.setProperty("is_highlighted", True)
        self.style().polish(self)
        QTimer.singleShot(1000, self._stop_pulse)

    def _stop_pulse(self) -> None:
        self.setProperty("is_highlighted", False)
        self.style().polish(self)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit()
        else:
            super().mousePressEvent(event)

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

        self._elapsed_time_seconds: int = 0
        self._timer = QTimer()
        self._timer.timeout.connect(self._update_time)

        self._board: Board | None = None
        self._ai: MinesweeperAI | None = None
        self._ai_thread: QThread | None = None
        self._ai_worker: AIWorker | None = None
        self._ai_calculation_id: int = 0
        self._probability_map_visible: bool = False
        self._advanced_ai: bool = advanced_ai
        self._leaderboard: Leaderboard = leaderboard

        self._tile_buttons: list[list[TileButton]] = []

        self._setup_ui()
        self._start_game()

    def _setup_ui(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setStretch(0, 4)
        main_layout.setStretch(1, 1)

        self._gameplay_view = QWidget()
        self._gameplay_layout = QVBoxLayout(self._gameplay_view)

        # BOARD
        self._game_board_layout = QGridLayout()
        self._game_board_layout.setHorizontalSpacing(1)
        self._game_board_layout.setVerticalSpacing(1)

        board_container = QWidget()
        board_container.setLayout(self._game_board_layout)
        board_container.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored
        )
        self._gameplay_layout.addWidget(
            board_container, stretch=10, alignment=Qt.AlignmentFlag.AlignCenter
        )

        # UTILITY
        self._utility_view = QWidget()
        self._utility_view.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        utility_layout = QHBoxLayout(self._utility_view)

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

        self._gameplay_layout.addWidget(self._utility_view, stretch=0)

        # DASHBOARD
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
        self._restart_button.clicked.connect(
            lambda: self._confirm_action(
                "Restart Game",
                "Are you sure you want to go restart? Your game progress will be lost",
                self._restart_game,
            )
        )
        dashboard_layout.addWidget(self._restart_button)
        self._restart_button.setDisabled(True)

        menu_button = QPushButton("Menu")
        menu_button.clicked.connect(self._return_to_menu)
        dashboard_layout.addWidget(menu_button)

        dashboard_layout.addStretch(1)

        main_layout.addWidget(self._gameplay_view, stretch=4)
        main_layout.addWidget(dashboard_view, stretch=1)

    def _return_to_menu(self) -> None:
        if self._board is not None and not self._board.is_generated:
            self.return_to_menu_requested.emit()
        else:
            self._confirm_action(
                "Return To Menu",
                "Are you sure you want to go back to menu? Your game progress will be lost",
                self.return_to_menu_requested.emit,
            )

    def _confirm_action(
        self, title: str, text: str, function: Callable[[], None]
    ) -> None:
        dialog = QMessageBox(self)
        dialog.setWindowTitle(title)
        dialog.setText(text)

        yes_button = dialog.addButton("Yes", QMessageBox.ButtonRole.AcceptRole)
        dialog.addButton("No", QMessageBox.ButtonRole.RejectRole)

        dialog.exec()

        if dialog.clickedButton() == yes_button:
            function()

    def _update_time(self) -> None:
        self._elapsed_time_seconds += 1
        self._time_elapsed_label.setText(
            f"Time Elapsed: {self._elapsed_time_seconds // 60}:{self._elapsed_time_seconds % 60:02d}"
        )

    def _start_game(self) -> None:
        self._board = Board(self._row_count, self._column_count, self._mine_count)
        self._ai = MinesweeperAI(
            self._row_count, self._column_count, self._mine_count, self._advanced_ai
        )

        for y in range(self._row_count):
            self._tile_buttons.append([])
            for x in range(self._column_count):
                button = TileButton(x, y)
                button.clicked.connect(lambda _, b=button: self._tile_clicked(b))
                button.right_clicked.connect(
                    lambda b=button: self._tile_right_clicked(b)
                )
                self._game_board_layout.addWidget(button, y, x)
                self._tile_buttons[y].append(button)

        self._resize_tile_buttons()

    def _restart_game(self) -> None:
        if self._advanced_ai:
            self._ai_toggle_probability_map_button.setDisabled(True)
            self._probability_map_visible = False

        self._tile_buttons.clear()

        self._elapsed_time_seconds = 0
        self._time_elapsed_label.setText("Time Elapsed: 0:00")

        self._mines_left_label.setText(f"Mines Left: {self._mine_count}")

        while self._game_board_layout.count():
            item: QLayoutItem | None = self._game_board_layout.takeAt(0)
            widget = item.widget()  # type: ignore
            if widget is not None:
                widget.deleteLater()

        self._start_game()

    def _handle_game_over(self) -> None:
        assert self._board is not None, "Game Over but no board yet"

        self._timer.stop()

        dialog = QMessageBox(self)
        dialog.setWindowTitle("Game Over")

        if self._board.state == GameState.WON:
            for mine in self._board.all_mines:
                self._show_flag(mine)
                self._mines_left_label.setText("Mines Left: 0")

            dialog.setText("You Won!")
            self._leaderboard.add_entry(
                self._difficulty,
                LeaderboardEntry(
                    self._player_name, self._mine_count, self._elapsed_time_seconds
                ),
            )
        else:
            for mine in self._board.all_mines:
                self._reveal_tile_visually(mine)
            self._ai_hide_probability_map()

            dialog.setText("You Lost")

        play_again_button = dialog.addButton(
            "Play Again", QMessageBox.ButtonRole.AcceptRole
        )
        return_to_menu = dialog.addButton("Menu", QMessageBox.ButtonRole.ActionRole)
        dialog.addButton("Exit", QMessageBox.ButtonRole.RejectRole)

        dialog.exec()

        if dialog.clickedButton() == play_again_button:
            self._restart_game()
        elif dialog.clickedButton() == return_to_menu:
            self.return_to_menu_requested.emit()
        else:
            QApplication.instance().quit()  # type: ignore

    def _tile_clicked(self, button: TileButton) -> None:
        assert self._board is not None and self._ai is not None, (
            "Left-click triggered without an active board"
        )
        if not self._board.is_generated:
            # 1000ms -> 1s
            self._timer.start(1000)
            self._restart_button.setEnabled(True)

        tiles_to_reveal: set[Tile] = self._board.handle_click(button.tile_position)

        if tiles_to_reveal and self._advanced_ai:
            self._ai_hide_probability_map()
            self._ai_toggle_probability_map_button.setDisabled(True)
            self.kill_ai_thread()

        for tile in tiles_to_reveal:
            if isinstance(tile, NumberTile):
                self._ai.add_knowledge(TilePosition(tile.x, tile.y), tile.value)
            elif isinstance(tile, EmptyTile):
                self._ai.add_knowledge(TilePosition(tile.x, tile.y), 0)
            self._reveal_tile_visually(tile)

        if (
            tiles_to_reveal
            and self._advanced_ai
            and self._board.state == GameState.ONGOING
        ):
            self._ai_calculate_probability_map()

        if self._board.state != GameState.ONGOING:
            self._handle_game_over()

    def _tile_right_clicked(self, button: TileButton) -> None:
        assert self._board is not None, "Right-click triggered without an active board"

        if not self._board.is_generated:
            return

        is_flagged: bool | None = self._board.toggle_flag(button.tile_position)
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
        button.setEnabled(False)
        button.setChecked(True)

        if isinstance(tile, NumberTile):
            button.setProperty("type", "Number")
            button.setStyleSheet(get_number_color_style(tile.value))
        else:
            button.setProperty("type", type(tile).__name__.removesuffix("Tile"))

        button.style().polish(button)
        button.setText(tile.get_display_value())

    def _ai_make_safe_move(self) -> None:
        assert self._ai is not None, (
            "AI Make Safe Move triggered without an active board"
        )

        safe_tile: TilePosition | None = self._ai.get_safe()
        if safe_tile is not None:
            button = self._tile_buttons[safe_tile.y][safe_tile.x]
            self._tile_clicked(button)
            button.pulse()

    def _ai_flag_mine(self) -> None:
        assert self._board is not None and self._ai is not None, (
            "AI Flag Mine triggered without an active board"
        )

        mine: TilePosition | None = self._ai.get_mine(self._board.flagged_positions)
        if mine is not None:
            self._tile_right_clicked(self._tile_buttons[mine.y][mine.x])

    def _ai_toggle_probability_map(self) -> None:
        self._probability_map_visible = not self._probability_map_visible

        if self._probability_map_visible:
            self._ai_show_probability_map()
        else:
            self._ai_hide_probability_map()

    def _ai_show_probability_map(self) -> None:
        assert self._ai is not None, (
            "AI Toggle Probability Map triggered without an active board"
        )

        for row in self._tile_buttons:
            for button in row:
                if button.isEnabled():
                    probability: float = 0
                    if button.tile_position in self._ai.safes:
                        probability = 0
                    elif button.tile_position in self._ai.mines:
                        probability = 1
                    elif button.tile_position in self._ai.probability_map:
                        probability = self._ai.probability_map[button.tile_position]
                    else:
                        probability = self._ai.dark_tile_mine_probability

                    button.set_probability(probability)

    def _ai_hide_probability_map(self) -> None:
        for row in self._tile_buttons:
            for button in row:
                if button.isEnabled():
                    button.set_probability(None)
                    button.reset_visuals(button.text() == "🚩")

    def _on_ai_probability_calculation_finish(self, calculation_id: int) -> None:
        if calculation_id != self._ai_calculation_id:
            return  # Ignoruj sygnały z zatrzymanych wątków

        if self._probability_map_visible:
            self._ai_show_probability_map()

        self._ai_toggle_probability_map_button.setDisabled(False)

    def _ai_calculate_probability_map(self) -> None:
        assert self._ai is not None, (
            "AI Calculate Probability Map triggered without an active board"
        )

        self._ai_calculation_id += 1
        self._ai_worker = AIWorker(self._ai, self._ai_calculation_id)
        self._ai_thread = QThread()
        self._ai_worker.moveToThread(self._ai_thread)

        self._ai_thread.started.connect(self._ai_worker.run)
        self._ai_worker.finished.connect(self._on_ai_probability_calculation_finish)
        self._ai_worker.finished.connect(self._ai_thread.quit)
        self._ai_worker.finished.connect(self._ai_worker.deleteLater)
        self._ai_thread.finished.connect(self._ai_thread.deleteLater)

        self._ai_thread.start()

    def kill_ai_thread(self) -> None:
        if (
            self._ai is not None
            and self._advanced_ai
            and self._ai_thread is not None
            and isValid(self._ai_thread)
            and self._ai_thread.isRunning()
        ):
            self._ai.request_probability_calculations_stop()
            self._ai_thread.quit()
            self._ai_thread.wait()
            self._ai.clear_probability_calculations_stop_request()

    def _resize_tile_buttons(self) -> None:
        dimensions: QRect = self._gameplay_view.contentsRect()
        available_width: int = dimensions.width()
        available_height: int = dimensions.height()

        if dimensions.width() <= 1:
            parent = self.parentWidget()
            if parent:
                available_width = round(parent.width() * 0.8)
                available_height = round(parent.height() * 0.9)
            else:
                return

        # Minimalny margines
        available_width = round(available_width * 0.9)
        available_height = round(available_height * 0.9)

        utility_height: int = self._utility_view.sizeHint().height()
        available_height -= utility_height

        tile_width: int = available_width // self._column_count
        tile_height: int = available_height // self._row_count

        square_size: int = min(tile_width, tile_height)

        square_size = max(10, min(square_size, 60))
        for row in self._tile_buttons:
            for button in row:
                if button.width() != square_size:
                    button.setFixedSize(square_size, square_size)

        base_font = int(0.5 * square_size)
        mini_font = int(0.25 * square_size)

        self.setStyleSheet(f"""
            TileButton {{ font-size: {base_font}px; }}
            TileButton[is_percentage="true"] {{ font-size: {mini_font}px; }}
        """)

    def resizeEvent(self, event: QResizeEvent) -> None:
        """
        Nadpisanie funkcji skalowania, aby pola planszy zmienialy sie w zaleznosci od wielkosci okna
        """
        self._resize_tile_buttons()

        super().resizeEvent(event)
