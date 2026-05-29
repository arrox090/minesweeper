from enum import Enum, StrEnum
from pathlib import Path
from typing import Dict, NamedTuple


class GameState(Enum):
    ONGOING = 1
    WON = 2
    LOST = 3


class Difficulty(StrEnum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"
    EXPERT = "EXPERT"


class BoardConfig(NamedTuple):
    row_count: int
    column_count: int
    default_mine_count: int
    min_mine_count: int
    max_mine_count: int


BOARD_CONFIG_MAP: Dict[Difficulty, BoardConfig] = {
    Difficulty.BEGINNER: BoardConfig(
        row_count=9,
        column_count=9,
        default_mine_count=10,
        min_mine_count=5,
        max_mine_count=20,
    ),
    Difficulty.INTERMEDIATE: BoardConfig(
        row_count=16,
        column_count=16,
        default_mine_count=40,
        min_mine_count=30,
        max_mine_count=60,
    ),
    Difficulty.ADVANCED: BoardConfig(
        row_count=20,
        column_count=20,
        default_mine_count=70,
        min_mine_count=50,
        max_mine_count=100,
    ),
    Difficulty.EXPERT: BoardConfig(
        row_count=16,
        column_count=30,
        default_mine_count=99,
        min_mine_count=80,
        max_mine_count=150,
    ),
}


class TileType(Enum):
    SAFE = 0
    MINE = 1


SCORE_MULTIPLIER: int = 100

# cofa do folderu wyzej (folder programu) i tworzy absolutna sciezke do data/leaderboard.json
LEADERBOARD_FILE_PATH = (
    Path(__file__).parent.parent / "data" / "leaderboard.json"
).resolve()

MAX_ENTRIES_PER_LEADERBOARD: int = 10
