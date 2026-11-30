import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from core.constants import (
    LEADERBOARD_FILE_PATH,
    MAX_ENTRIES_PER_LEADERBOARD,
    SCORE_MULTIPLIER,
    Difficulty,
)


@dataclass
class LeaderboardEntry:
    player_name: str
    mine_count: int
    time: int

    @property
    def score(self) -> int:
        # uzywamy property zamiast post_init i self.score, aby asdict nie zapisywało score do pliku json
        return round((self.mine_count**2 / max(1, self.time)) * SCORE_MULTIPLIER)


class Leaderboard:
    def __init__(self, file_path: Path | None = None) -> None:
        self._file_path: Path = file_path or LEADERBOARD_FILE_PATH

        self._leaderboard_entries: dict[Difficulty, list[LeaderboardEntry]] = (
            defaultdict(list)
        )
        self._load_leaderboard()

    def _load_leaderboard(self) -> None:
        try:
            text: str = self._file_path.read_text(encoding="utf-8").strip()
            if not text:
                return

            temp_entries: dict[str, list[dict[str, Any]]] = json.loads(text)
        except FileNotFoundError:
            return
        except (OSError, json.JSONDecodeError) as e:
            print(f"Leaderboard file is corrupted or inaccessible: {e}")
            return
        except Exception as e:
            print(f"Unexpected error loading leaderboard: {e}")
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
                        f"WARNING: Skipping entry ({entry_dict}). Not all required keys were found: {e}"
                    )
                except TypeError as e:
                    print(
                        f"WARNING: Skipping entry ({entry_dict}). One or more value is in an incorrect type: {e}"
                    )
                except Exception as e:
                    print(
                        f"WARNING: Skipping entry ({entry_dict}). Unexpected parsing error: {e}"
                    )

            self._leaderboard_entries[Difficulty[difficulty_str]].sort(
                key=lambda e: e.score, reverse=True
            )

    def _save_leaderboard(self) -> None:
        # Musimy zamienic obiekt LeaderboardEntry na slowniki zeby json wiedzial jak to zapisac
        json_safe_dict: dict[str, list[dict[str, Any]]] = {
            difficulty: [asdict(entry) for entry in entries]
            for difficulty, entries in self._leaderboard_entries.items()
        }

        try:
            self._file_path.parent.mkdir(exist_ok=True)
            with self._file_path.open("w", encoding="utf-8") as file:
                json.dump(json_safe_dict, file, indent=2)
        except OSError as e:
            print(f"Could not save leaderboard to disk: {e}")

    def add_entry(self, difficulty: Difficulty, entry: LeaderboardEntry) -> None:
        current_entry_list: list[LeaderboardEntry] = self._leaderboard_entries.get(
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

        # Zapisujemy tylko MAX_ENTRIES_PER_LEADERBOARD najlepszych wynikow
        self._leaderboard_entries[difficulty] = current_entry_list[
            :MAX_ENTRIES_PER_LEADERBOARD
        ]

        self._save_leaderboard()

    @property
    def leaderboard_entries(self) -> dict[Difficulty, list[LeaderboardEntry]]:
        return self._leaderboard_entries
