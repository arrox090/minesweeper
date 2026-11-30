import pytest

from core.board import Board
from core.constants import GameState
from core.tiles import MineTile, TilePosition


@pytest.fixture
def board():
    return Board(16, 16, 40)


def test_board_generation_on_click(board):
    board.handle_click(TilePosition(0, 0))
    assert board.is_generated


def test_flagging_tiles(board):
    board.handle_click(TilePosition(0, 0))

    tile_to_flag = TilePosition(2, 2)
    board.toggle_flag(tile_to_flag)

    assert tile_to_flag in board.flagged_positions


def test_mine_tile_type(board):
    board.handle_click(TilePosition(0, 0))

    mine_tile = list(board.all_mines)[0]

    assert isinstance(mine_tile, MineTile)


def test_game_finished_toggle_flag_return_none(board):
    board.handle_click(TilePosition(0, 0))
    board._game_state = GameState.WON

    assert board.toggle_flag(TilePosition(1, 1)) is None
