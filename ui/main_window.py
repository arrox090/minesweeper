from PySide6.QtGui import QCloseEvent, QResizeEvent, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QLabel,
    QMainWindow,
    QWidget,
)

from core.constants import BOARD_CONFIG_MAP, BoardConfig, Difficulty
from ui.game_view import GameView
from ui.menu_view import MenuView
from core.leaderboard import Leaderboard
from typing import Optional
from ui.styles import BASE_WINDOW_WIDTH, MAIN_QSS


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self._leaderboard = Leaderboard()

        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setStyleSheet(MAIN_QSS)

        main_view = QWidget()
        main_layout = QVBoxLayout(main_view)

        # HEADER
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)

        header_spacer = QWidget()
        header_spacer.setFixedSize(40, 40)
        header_layout.addWidget(header_spacer)

        self._title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        self._title.setObjectName("TitleLabel")
        header_layout.addWidget(self._title, stretch=1)

        quit_button = QPushButton("✕")
        quit_button.setObjectName("QuitButton")
        quit_button.setFixedSize(40, 40)
        quit_button.clicked.connect(self.close)
        header_layout.addWidget(quit_button)

        main_layout.addLayout(header_layout)

        # BODY
        self._stacked_view = QStackedWidget()

        self._menu_view = MenuView(self._leaderboard)
        self._menu_view.start_game_requested.connect(self._start_game)
        self._stacked_view.addWidget(self._menu_view)

        self._game_view: Optional[GameView] = None

        main_layout.addWidget(self._stacked_view)

        self.setCentralWidget(main_view)

    def _start_game(
        self,
        difficulty: Difficulty,
        mine_count: int,
        player_name: str,
        advanced_ai: bool,
    ) -> None:
        assert self._game_view is None, (
            "Game view is not None, but should be deleted, as in menu right now"
        )

        difficulty_board_config: BoardConfig = BOARD_CONFIG_MAP[difficulty]

        self._game_view = GameView(
            difficulty,
            difficulty_board_config.row_count,
            difficulty_board_config.column_count,
            mine_count,
            player_name,
            advanced_ai,
            self._leaderboard,
        )
        self._game_view.return_to_menu_requested.connect(self._return_to_menu)

        self._stacked_view.addWidget(self._game_view)
        self._stacked_view.setCurrentWidget(self._game_view)

    def _return_to_menu(self) -> None:
        self._stacked_view.setCurrentWidget(self._menu_view)

        if self._game_view is not None:
            self._stacked_view.removeWidget(self._game_view)
            self._game_view.deleteLater()
            self._game_view = None

        self._menu_view.refresh_ui()

    def resizeEvent(self, event: QResizeEvent) -> None:
        """Nadpisanie funkcji skalowania, aby tytul sie powiekszal wraz ze zwiekszeniem okna"""
        scale: float = self.width() / BASE_WINDOW_WIDTH
        scale = max(0.9, min(scale, 1.4))

        self._title.setStyleSheet(f"font-size: {int(52 * scale)}px;")

        super().resizeEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._game_view is not None:
            self._game_view.kill_ai_thread()
        event.accept()
