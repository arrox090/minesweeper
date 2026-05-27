from dataclasses import dataclass, field, asdict
from core.constants import (
    MAX_ENTRIES_PER_LEADERBOARD,
    SCORE_MULTIPLIER,
    LEADERBOARD_FILE_PATH,
    Difficulty,
)
import json
from typing import Dict, List, Any
from collections import defaultdict


@dataclass
class LeaderboardEntry:
    player_name: str
    mine_count: int
    time: int

    # TODO: add the divide by 0 exception
    @property
    def score(self) -> int:
        # uzywamy property zamiast post_init i self.score zeby asdict nie zapisywalo score do pliku json
        return round((self.mine_count**2 / self.time) * SCORE_MULTIPLIER)


class Leaderboard:
    def __init__(self) -> None:
        self._leaderboard_entries: Dict[Difficulty, List[LeaderboardEntry]] = (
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

        for difficulty_str, entries in temp_entries.items():
            for entry_dict in entries:
                try:
                    entry_object = LeaderboardEntry(
                        entry_dict.get("player_name", "Unknown"),
                        entry_dict["mine_count"],
                        entry_dict["time"],
                    )
                    self._leaderboard_entries[Difficulty[difficulty_str]].append(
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
            self._leaderboard_entries[Difficulty[difficulty_str]].sort(
                key=lambda e: e.score, reverse=True
            )

    def _save_leaderboard(self) -> None:
        # Musimy zamienic instancje LeaderboardEntry na slowniki zeby json wiedzial jak to zapisac
        json_safe_dict: Dict[str, List[Dict[str, Any]]] = {
            difficulty: [asdict(entry) for entry in entries]
            for difficulty, entries in self._leaderboard_entries.items()
        }

        with LEADERBOARD_FILE_PATH.open("w", encoding="utf-8") as file:
            json.dump(json_safe_dict, file, indent=2)

    def add_entry(self, difficulty: Difficulty, entry: LeaderboardEntry) -> None:
        current_entry_list: List[LeaderboardEntry] = self._leaderboard_entries.get(
            difficulty, []
        )

        assert len(current_entry_list) <= MAX_ENTRIES_PER_LEADERBOARD, (
            f"Leaderboard entries list for {difficulty} exceeded {MAX_ENTRIES_PER_LEADERBOARD} items, which is the max!"
        )

        if (
            len(current_entry_list) == MAX_ENTRIES_PER_LEADERBOARD
            and entry.score < current_entry_list[-1].score
        ):
            return

        current_entry_list.append(entry)
        current_entry_list.sort(key=lambda e: e.score, reverse=True)
        self._leaderboard_entries[difficulty] = current_entry_list[
            :MAX_ENTRIES_PER_LEADERBOARD
        ]

        self._save_leaderboard()

    @property
    def leaderboard_entries(self) -> Dict[Difficulty, List[LeaderboardEntry]]:
        return self._leaderboard_entries
