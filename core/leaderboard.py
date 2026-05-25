from dataclasses import dataclass, field, asdict
from core.constants import (
    MAX_ENTRIES_PER_LEADERBOARD,
    SCORE_MULTIPLIER,
    LEADERBOARD_FILE_PATH,
    BoardSize,
)
import json
from typing import Dict, List, Any
from collections import defaultdict


@dataclass
class LeaderboardEntry:
    username: str
    mine_count: int
    time: int
    score: int = field(init=False)

    # TODO: add the divide by 0 exception
    def __post_init__(self) -> None:
        self.score = round((self.mine_count**2 / self.time) * SCORE_MULTIPLIER)

    def __lt__(self, other) -> bool:
        if not isinstance(other, LeaderboardEntry):
            return NotImplemented
        return self.score < other.score


class Leaderboard:
    def __init__(self) -> None:
        self._leaderboard_entries: Dict[BoardSize, List[LeaderboardEntry]] = (
            defaultdict(list)
        )
        self._load_leaderboard()

    def _load_leaderboard(self) -> None:

        if not LEADERBOARD_FILE_PATH.is_file():
            return

        text = LEADERBOARD_FILE_PATH.read_text(encoding="utf-8").strip()

        if not text:
            return

        try:
            temp_entries = json.loads(text)
        except json.JSONDecodeError as e:
            print(f"Leaderboard file is corrupted (invalid JSON syntax)! | {e}")
            return

        for board_size_str, entries in temp_entries.items():
            for entry_dict in entries:
                try:
                    entry_object = LeaderboardEntry(
                        entry_dict.get("username", "Unknown"),
                        entry_dict["mine_count"],
                        entry_dict["time"],
                    )
                    self._leaderboard_entries[BoardSize[board_size_str]].append(
                        entry_object
                    )
                except KeyError as e:
                    print(
                        f"WARNING: Skipping entry ({entry_dict}). Not all required keys were found | {e}"
                    )
                except TypeError as e:
                    print(
                        f"WARNING: Skipping entry ({entry_dict}). One or more value is in incorrect type | {e}"
                    )
            self._leaderboard_entries[BoardSize[board_size_str]].sort(reverse=True)

    def _save_leaderboard(self) -> None:
        # Musimy zamienic instancje LeaderboardEntry na slowniki zeby json wiedzial jak to zapisac
        json_safe_dict: Dict[str, List[Dict[str, Any]]] = {
            board_size: [asdict(entry) for entry in entries]
            for board_size, entries in self._leaderboard_entries.items()
        }

        with LEADERBOARD_FILE_PATH.open("w", encoding="utf-8") as file:
            json.dump(json_safe_dict, file, indent=2)

    def add_entry(self, board_size: BoardSize, entry: LeaderboardEntry) -> None:
        current_entry_list: List[LeaderboardEntry] = self._leaderboard_entries.get(
            board_size, []
        )

        assert len(current_entry_list) <= MAX_ENTRIES_PER_LEADERBOARD, (
            f"Leaderboard entries list for {board_size} exceeded MAX_ENTRIES_PER_LEADERBOARD items!"
        )

        if (
            len(current_entry_list) == MAX_ENTRIES_PER_LEADERBOARD
            and entry < current_entry_list[-1]
        ):
            return

        current_entry_list.append(entry)
        current_entry_list.sort(reverse=True)
        self._leaderboard_entries[board_size] = current_entry_list[
            :MAX_ENTRIES_PER_LEADERBOARD
        ]

        self._save_leaderboard()
