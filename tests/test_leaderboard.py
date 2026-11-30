import pytest

from core.constants import Difficulty
from core.leaderboard import Leaderboard, LeaderboardEntry


@pytest.fixture
def leaderboard(tmp_path):
    return Leaderboard(file_path=tmp_path / "test.json")


def test_leaderboard_entries_sorting(leaderboard):
    slow_leaderboard_entry = LeaderboardEntry("slow", 10, 100)
    fast_leaderboard_entry = LeaderboardEntry("fast", 10, 10)
    leaderboard.add_entry(Difficulty.BEGINNER, slow_leaderboard_entry)
    leaderboard.add_entry(Difficulty.BEGINNER, fast_leaderboard_entry)
    assert (
        leaderboard.leaderboard_entries[Difficulty.BEGINNER][0]
        == fast_leaderboard_entry
    )


def test_leaderboard_max_entries(leaderboard):
    for i in range(15):
        leaderboard.add_entry(
            Difficulty.INTERMEDIATE, LeaderboardEntry(f"player{i}", 35, 10 + (i + 1))
        )

    assert len(leaderboard.leaderboard_entries[Difficulty.INTERMEDIATE]) == 10


def test_leaderboard_entry_saving(tmp_path):
    leaderboard1 = Leaderboard(file_path=tmp_path / "test.json")
    entry = LeaderboardEntry("player", 150, 5256)
    leaderboard1.add_entry(Difficulty.EXPERT, entry)

    leaderboard2 = Leaderboard(file_path=tmp_path / "test.json")
    expert_entries = leaderboard2.leaderboard_entries[Difficulty.EXPERT]
    assert len(expert_entries) == 1 and expert_entries[0] == entry
