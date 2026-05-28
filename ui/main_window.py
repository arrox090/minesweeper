from PySide6.QtGui import QFont, Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QLabel,
    QLayout,
    QMainWindow,
    QWidget,
)

from core.constants import BOARD_CONFIG_MAP, BoardConfig, Difficulty
from ui.game_view import GameView
from ui.menu_view import MenuView
from core.leaderboard import Leaderboard
from typing import Optional
from ui.styles import MAIN_QSS


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self._leaderboard = Leaderboard()
        self.setStyleSheet(MAIN_QSS)

        main_view = QWidget()
        main_layout = QVBoxLayout(main_view)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        # Spacer to balance the quit button and center the title
        header_spacer = QWidget()
        header_spacer.setFixedSize(40, 40)
        header_layout.addWidget(header_spacer)

        title = QLabel("MineSweeper", alignment=Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("TitleLabel")
        header_layout.addWidget(title, stretch=1)

        quit_button = QPushButton("✕")
        quit_button.setObjectName("QuitButton")
        quit_button.setFixedSize(40, 40)
        quit_button.clicked.connect(self.close)
        header_layout.addWidget(quit_button)

        main_layout.addLayout(header_layout)

        self._menu_view = MenuView(self._leaderboard)
        self._menu_view.start_game_requested.connect(self._start_game)
        self._game_view: Optional[GameView] = None
        self._stacked_view = QStackedWidget()
        self._stacked_view.addWidget(self._menu_view)

        main_layout.addWidget(self._stacked_view)
        # Removed SetFixedSize to allow window resizing

        self.setCentralWidget(main_view)
        self.resize(1100, 800)

    def _start_game(
        self,
        difficulty: Difficulty,
        mine_count: int,
        player_name: str,
        advanced_ai: bool,
    ) -> None:
        assert self._game_view is None, (
            "Have game view but should be deleted, as in menu right now"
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

    def resizeEvent(self, event):
        """Scale the main title proportionally with window width."""
        base_width = 1200
        scale = self.width() / base_width
        scale = max(0.9, min(scale, 1.4))

        # Target the TitleLabel by object name
        title = self.findChild(QLabel, "TitleLabel")
        if title:
            title.setStyleSheet(f"font-size: {int(52 * scale)}px;")

        super().resizeEvent(event)
