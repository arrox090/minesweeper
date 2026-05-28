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
    Difficulty.BEGINNER: BoardConfig(9, 9, 10, 5, 20),
    Difficulty.INTERMEDIATE: BoardConfig(16, 16, 40, 30, 60),
    Difficulty.ADVANCED: BoardConfig(20, 20, 70, 50, 100),
    Difficulty.EXPERT: BoardConfig(16, 30, 99, 80, 150),
}


class TileType(Enum):
    SAFE = 0
    MINE = 1


SCORE_MULTIPLIER: int = 100

# cofa w folder wyzej (do folderu programu) i tworzy absolutna sciezke do data/leaderboard.json
LEADERBOARD_FILE_PATH = (
    Path(__file__).parent.parent / "data" / "leaderboard.json"
).resolve()

MAX_ENTRIES_PER_LEADERBOARD: int = 10
