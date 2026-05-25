from enum import Enum, StrEnum
from pathlib import Path


class GameState(Enum):
    ONGOING = 1
    WON = 2
    LOST = 3


class BoardSize(StrEnum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"
    EXPERT = "EXPERT"


SCORE_MULTIPLIER: int = 100

# cofa w folder wyzej (do folderu programu) i tworzy absolutna sciezke do data/leaderboard.json
LEADERBOARD_FILE_PATH = (
    Path(__file__).parent.parent / "data" / "leaderboard.json"
).resolve()

MAX_ENTRIES_PER_LEADERBOARD: int = 10
