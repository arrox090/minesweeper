from PySide6.QtCore import Signal
from PySide6.QtGui import QBrush, QColor, QFont, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
    QCheckBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from typing import List, Optional
from core.constants import BOARD_CONFIG_MAP, BoardConfig, Difficulty
from core.leaderboard import Leaderboard
from ui.styles import COLORS


class MenuView(QWidget):
    # poziom trudnosci, liczba min, nazwa gracza, zaawansowany AI (prawdopodobienstwa miny na kazdym polu)
    start_game_requested = Signal(Difficulty, int, str, bool)

    def __init__(self, leaderboard: Leaderboard) -> None:
        super().__init__()

        self._leaderboard: Leaderboard = leaderboard

        self._setup_ui()

        self._recreate_leaderboard_table(Difficulty.BEGINNER)

    def _setup_ui(self) -> None:
        # Main layout for the whole screen
        outer_layout = QVBoxLayout(self)
        outer_layout.addStretch(1)

        # The "Hub" where all the action is
        hub_widget = QWidget()
        hub_layout = QHBoxLayout(hub_widget)
        hub_layout.setSpacing(30)
        hub_layout.setContentsMargins(40, 0, 40, 0)

        # Leaderboard (Left side of hub)
        leaderboard_widget = QWidget()
        leaderboard_widget.setMaximumWidth(850)
        leaderboard_layout = QVBoxLayout(leaderboard_widget)
        leaderboard_layout.setContentsMargins(0, 0, 0, 0)
        leaderboard_layout.setSpacing(15)

        leaderboard_label = QLabel(
            "Leaderboard", alignment=Qt.AlignmentFlag.AlignCenter
        )
        leaderboard_label.setObjectName("MenuHeader")
        leaderboard_layout.addWidget(leaderboard_label)

        self._leaderboard_table = QTableWidget()
        self._leaderboard_table.setColumnCount(5)
        self._leaderboard_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Exact height for 10 entries + header
        self._leaderboard_table.setFixedHeight(400)
        self._leaderboard_table.setHorizontalHeaderLabels(
            ["Rank", "Player", "Score", "Mines", "Time"]
        )
        self._leaderboard_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._leaderboard_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Fixed
        )
        self._leaderboard_table.setColumnWidth(0, 60)
        self._leaderboard_table.verticalHeader().setVisible(False)
        self._leaderboard_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self._leaderboard_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self._leaderboard_table.setAlternatingRowColors(True)
        self._leaderboard_table.setShowGrid(False)

        leaderboard_layout.addWidget(self._leaderboard_table)

        # Settings (Right side of hub)
        settings_widget = QWidget()
        settings_widget.setMinimumWidth(250)
        settings_widget.setMaximumWidth(450)
        settings_layout = QVBoxLayout(settings_widget)
        settings_layout.setContentsMargins(10, 0, 10, 0)
        settings_layout.setSpacing(15)

        settings_label = QLabel("Game Settings", alignment=Qt.AlignmentFlag.AlignCenter)
        settings_label.setObjectName("MenuHeader")
        settings_layout.addWidget(settings_label)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self._player_name_input = QLineEdit(placeholderText="Enter your name...")
        self._player_name_input.textChanged.connect(
            self._refresh_leaderboard_table_highlighting
        )
        player_name_label = QLabel("Player: ")
        player_name_label.setObjectName("SettingsLabel")
        form_layout.addRow(player_name_label, self._player_name_input)

        mine_count_layout = QVBoxLayout()
        mine_count_layout.setSpacing(0)
        self._mine_count_label = QLabel(
            "",
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        self._mine_count_label.setObjectName("DashboardLabel")
        mine_count_layout.addWidget(
            self._mine_count_label, alignment=Qt.AlignmentFlag.AlignCenter
        )

        self._mine_count_slider = QSlider(orientation=Qt.Orientation.Horizontal)  # type: ignore
        self._mine_count_slider.valueChanged.connect(
            lambda x: self._mine_count_label.setText(f"{x} Mines")
        )
        mine_count_layout.addWidget(
            self._mine_count_slider, alignment=Qt.AlignmentFlag.AlignCenter
        )
        self._reset_mine_slider(Difficulty.BEGINNER)

        mine_count_label = QLabel("Mines: ")
        mine_count_label.setObjectName("SettingsLabel")
        form_layout.addRow(mine_count_label, mine_count_layout)
        settings_layout.addLayout(form_layout)

        self._advanced_ai_toggle = QCheckBox("OFF")
        self._advanced_ai_toggle.setObjectName("AdvancedAIToggle")
        self._advanced_ai_toggle.toggled.connect(
            lambda checked: self._advanced_ai_toggle.setText("ON" if checked else "OFF")
        )
        advanced_ai_label = QLabel("Advanced AI: ")
        advanced_ai_label.setObjectName("SettingsLabel")
        form_layout.addRow(advanced_ai_label, self._advanced_ai_toggle)

        settings_layout.addSpacing(10)

        difficulty_container = QWidget()
        difficulty_inner_layout = QVBoxLayout(difficulty_container)
        difficulty_inner_layout.setContentsMargins(0, 0, 0, 0)
        difficulty_inner_layout.setSpacing(0)  # Zero spacing for maximum proximity

        difficulty_label = QLabel(
            "Difficulty Selection", alignment=Qt.AlignmentFlag.AlignCenter
        )
        difficulty_label.setObjectName("SettingsLabel")
        difficulty_inner_layout.addWidget(difficulty_label)

        difficulty_chooser_layout = QGridLayout()
        difficulty_chooser_layout.setSpacing(8)
        difficulty_chooser_layout.setContentsMargins(
            0, 5, 0, 0
        )  # Small top margin for buttons
        self._difficulty_button_group = QButtonGroup()
        for i, difficulty in enumerate(Difficulty):
            button = QPushButton(difficulty.value)
            button.setCheckable(True)
            button.setMinimumHeight(40)
            if i == 0:
                button.setChecked(True)

            self._difficulty_button_group.addButton(button, i)

            row: int = i // 2
            column: int = i % 2
            difficulty_chooser_layout.addWidget(button, row, column)

        self._difficulty_button_group.idClicked.connect(self._on_difficulty_changed)
        difficulty_inner_layout.addLayout(difficulty_chooser_layout)
        settings_layout.addWidget(difficulty_container)

        settings_layout.addSpacing(25)

        # START BUTTON
        start_button = QPushButton("START NEW GAME")
        start_button.setObjectName("StartButton")
        start_button.setMinimumHeight(60)
        start_button.clicked.connect(self._on_start_game)
        settings_layout.addWidget(start_button)

        # Assemble Hub
        hub_layout.addWidget(leaderboard_widget, stretch=4)
        hub_layout.addWidget(settings_widget, stretch=1)

        # Let the hub expand horizontally
        outer_layout.addWidget(hub_widget)
        outer_layout.addStretch(1)

    def resizeEvent(self, event):
        """Dynamic scaling of fonts and table heights based on window width."""
        base_width = 1200
        scale = self.width() / base_width

        # Clamp scale to ensure it doesn't get too small or comically large
        scale = max(0.9, min(scale, 1.4))

        # Scale fonts using a dynamic stylesheet on the widget itself
        self.setStyleSheet(f"""
            QLabel#MenuHeader {{ font-size: {int(28 * scale)}px; }}
            QLabel#DashboardLabel {{ font-size: {int(18 * scale)}px; }}
            QLabel#SettingsLabel {{ font-size: {int(16 * scale)}px; }}
            QPushButton#StartButton {{ font-size: {int(22 * scale)}px; }}
            QLineEdit {{ font-size: {int(15 * scale)}px; }}
            QTableWidget {{ font-size: {int(14 * scale)}px; }}
        """)

        # Scale slider components but cap their max size for wider windows
        self._mine_count_label.setFixedWidth(min(int(120 * scale), 150))
        self._mine_count_slider.setFixedWidth(min(int(150 * scale), 180))

        # Scale Leaderboard Table Height (increased base height)
        new_table_height = int(450 * scale)
        self._leaderboard_table.setFixedHeight(new_table_height)

        # Scale row height so they fill the table
        header_height = self._leaderboard_table.horizontalHeader().height()
        row_height = (self._leaderboard_table.height() - header_height) // 10
        self._leaderboard_table.verticalHeader().setDefaultSectionSize(
            max(row_height, 35)
        )

        super().resizeEvent(event)

    def _recreate_leaderboard_table(self, difficulty: Difficulty) -> None:

        entries = self._leaderboard.leaderboard_entries.get(difficulty, [])
        self._leaderboard_table.setRowCount(len(entries))

        for row, entry in enumerate(entries):
            for column, value in enumerate(
                [
                    str(row + 1),
                    entry.player_name,
                    str(entry.score),
                    str(entry.mine_count),
                    f"{entry.time}s",
                ]
            ):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self._leaderboard_table.setItem(row, column, item)

        self._refresh_leaderboard_table_highlighting()

    def _refresh_leaderboard_table_highlighting(self):
        for row in range(self._leaderboard_table.rowCount()):
            # Rank is 0, Player is 1
            name_item = self._leaderboard_table.item(row, 1)
            if (
                self._player_name_input.text().strip().lower()
                == name_item.text().lower()
            ):
                for column in range(self._leaderboard_table.columnCount()):
                    item = self._leaderboard_table.item(row, column)
                    item.setBackground(QColor(COLORS["accent"]))
                    item.setForeground(QColor(COLORS["background"]))
            else:
                for column in range(self._leaderboard_table.columnCount()):
                    item = self._leaderboard_table.item(row, column)
                    item.setBackground(QBrush())
                    item.setForeground(QColor(COLORS["text"]))

    def _on_difficulty_changed(self, difficulty_id: int):
        new_difficulty: Difficulty = list(Difficulty)[difficulty_id]
        self._reset_mine_slider(new_difficulty)
        self._recreate_leaderboard_table(new_difficulty)

    def _reset_mine_slider(self, difficulty: Difficulty) -> None:
        difficulty_board_config: BoardConfig = BOARD_CONFIG_MAP[difficulty]
        self._mine_count_slider.setRange(
            difficulty_board_config.min_mine_count,
            difficulty_board_config.max_mine_count,
        )
        self._mine_count_slider.setValue(difficulty_board_config.default_mine_count)

    def _on_start_game(self) -> None:
        difficulty: Difficulty = list(Difficulty)[
            self._difficulty_button_group.checkedId()
        ]
        mine_count: int = self._mine_count_slider.value()
        player_name: str = self._player_name_input.text()
        advanced_ai: bool = self._advanced_ai_toggle.isChecked()

        self.start_game_requested.emit(difficulty, mine_count, player_name, advanced_ai)

    def refresh_ui(self) -> None:
        difficulty: Difficulty = list(Difficulty)[
            self._difficulty_button_group.checkedId()
        ]
        self._recreate_leaderboard_table(difficulty)
