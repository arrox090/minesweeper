from PySide6.QtCore import Signal
from PySide6.QtGui import QBrush, QColor, QFont, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QButtonGroup,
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


class MenuView(QWidget):
    # poziom trudnosci, liczba min, nazwa gracza
    start_game_requested = Signal(Difficulty, int, str)

    def __init__(self, leaderboard: Leaderboard) -> None:
        super().__init__()

        self._leaderboard: Leaderboard = leaderboard

        self._setup_ui()

        self._recreate_leaderboard_table(Difficulty.BEGINNER)

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)

        separator_layout = QHBoxLayout()
        start_button = QPushButton("START GAME")
        start_button.clicked.connect(self._on_start_game)

        headers_font = QFont()
        headers_font.setBold(True)
        headers_font.setPointSize(20)

        # Leaderboard (Left side)
        leaderboard_widget = QWidget()
        leaderboard_layout = QVBoxLayout(leaderboard_widget)

        leaderboard_label = QLabel(
            "Leaderboard", alignment=Qt.AlignmentFlag.AlignCenter
        )
        leaderboard_label.setFont(headers_font)
        leaderboard_layout.addWidget(leaderboard_label)

        self._leaderboard_table = QTableWidget()
        self._leaderboard_table.setColumnCount(4)
        self._leaderboard_table.setHorizontalHeaderLabels(
            ["Player", "Score", "Mines", "Time"]
        )
        self._leaderboard_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._leaderboard_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self._leaderboard_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self._leaderboard_table.setAlternatingRowColors(True)
        self._leaderboard_table.setShowGrid(False)

        leaderboard_layout.addWidget(self._leaderboard_table)

        # Settings (right side)
        settings_entry_font = QFont()
        settings_entry_font.setPointSize(20)

        settings_widget = QWidget()
        settings_layout = QVBoxLayout(settings_widget)

        settings_label = QLabel("Settings", alignment=Qt.AlignmentFlag.AlignCenter)
        settings_label.setFont(headers_font)
        settings_layout.addWidget(settings_label)

        form_layout = QFormLayout()
        self._player_name_input = QLineEdit(placeholderText="Enter name...")
        self._player_name_input.textChanged.connect(
            self._refresh_leaderboard_table_highlighting
        )
        player_name_label = QLabel("Player: ")
        player_name_label.setFont(settings_entry_font)
        form_layout.addRow(player_name_label, self._player_name_input)

        mine_count_layout = QVBoxLayout()
        self._mine_count_label = QLabel(
            "",
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        mine_count_layout.addWidget(self._mine_count_label)

        self._mine_count_slider = QSlider(orientation=Qt.Orientation.Horizontal)  # type: ignore
        self._mine_count_slider.valueChanged.connect(
            lambda x: self._mine_count_label.setText(str(x))
        )
        mine_count_layout.addWidget(self._mine_count_slider)
        self._reset_mine_slider(Difficulty.BEGINNER)

        mine_count_label = QLabel("Mines: ")
        mine_count_label.setFont(settings_entry_font)
        form_layout.addRow(mine_count_label, mine_count_layout)
        settings_layout.addLayout(form_layout)

        difficulty_label = QLabel("Difficulty", alignment=Qt.AlignmentFlag.AlignCenter)
        difficulty_label.setFont(settings_entry_font)
        settings_layout.addWidget(difficulty_label)

        difficulty_chooser_layout = QGridLayout()
        self._difficulty_button_group = QButtonGroup()
        for i, difficulty in enumerate(Difficulty):
            button = QPushButton(difficulty.value)
            button.setCheckable(True)
            if i == 0:
                button.setChecked(True)

            self._difficulty_button_group.addButton(button, i)

            row: int = i // 2
            column: int = i % 2
            difficulty_chooser_layout.addWidget(button, row, column)

        self._difficulty_button_group.idClicked.connect(self._on_difficulty_changed)
        settings_layout.addLayout(difficulty_chooser_layout)

        # Connecting everything
        separator_layout.addWidget(leaderboard_widget)
        separator_layout.addWidget(settings_widget)

        main_layout.addLayout(separator_layout)
        main_layout.addWidget(start_button)

    def _recreate_leaderboard_table(self, difficulty: Difficulty) -> None:
        entries = self._leaderboard.leaderboard_entries.get(difficulty, [])
        self._leaderboard_table.setRowCount(len(entries))

        for row, entry in enumerate(entries):
            # TODO: create constant for this maybe in styles
            for column, value in enumerate(
                [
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
        # TODO: pass that here or just make the label class variable
        # TODO: if someone types fast wont it break?
        # TODO: same for mine slider
        for row in range(self._leaderboard_table.rowCount()):
            name_item = self._leaderboard_table.item(row, 0)
            if self._player_name_input.text().lower() == name_item.text().lower():
                for column in range(self._leaderboard_table.columnCount()):
                    item = self._leaderboard_table.item(row, column)
                    # TODO: change color!
                    item.setBackground(QColor("yellow"))
            else:
                for column in range(self._leaderboard_table.columnCount()):
                    item = self._leaderboard_table.item(row, column)
                    item.setBackground(QBrush())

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

        self.start_game_requested.emit(difficulty, mine_count, player_name)

    def refresh_ui(self) -> None:
        difficulty: Difficulty = list(Difficulty)[
            self._difficulty_button_group.checkedId()
        ]
        self._recreate_leaderboard_table(difficulty)
