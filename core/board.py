import random

from core.constants import GameState
from core.tiles import EmptyTile, MineTile, NumberTile, Tile, TilePosition


class Board:
    def __init__(self, row_count: int, column_count: int, mine_count: int) -> None:
        self._board: list[list[Tile]] = []

        self._row_count: int = row_count
        self._column_count: int = column_count
        self._mine_count: int = mine_count

        self._is_generated: bool = False
        self._game_state = GameState.ONGOING

        self._all_mines: set[MineTile] = set()
        self._flagged_tiles: set[Tile] = set()
        self._revealed_tiles_count: int = 0

    def _generate_board(self, first_tile: TilePosition) -> None:
        all_tiles: set[TilePosition] = {
            TilePosition(x, y)
            for y in range(self._row_count)
            for x in range(self._column_count)
        }

        # Tiles that can't be mines: the first clicked tile and its neighbours
        safe_tiles: set[TilePosition] = self._get_neighbors(*first_tile)
        safe_tiles.add(first_tile)

        possible_mine_tiles: set[TilePosition] = all_tiles - safe_tiles

        assert self._mine_count <= len(possible_mine_tiles), (
            f"Mine count ({self._mine_count}) exceeds available tiles ({len(possible_mine_tiles)})!"
        )

        # Randomly choose the mine positions
        mines: set[TilePosition] = set(
            random.sample(list(possible_mine_tiles), self._mine_count)
        )

        # Create the right tile class for every position and add it to the board
        for y in range(self._row_count):
            self._board.append([])
            for x in range(self._column_count):
                if TilePosition(x, y) in mines:
                    mine_tile = MineTile(x, y)
                    self._board[y].append(mine_tile)
                    self._all_mines.add(mine_tile)
                else:
                    number_of_surrounding_mines: int = sum(
                        1 for tile in self._get_neighbors(x, y) if tile in mines
                    )
                    if number_of_surrounding_mines == 0:
                        self._board[y].append(EmptyTile(x, y))
                    else:
                        self._board[y].append(
                            NumberTile(x, y, number_of_surrounding_mines)
                        )

        self._is_generated = True

    def _get_neighbors(self, x: int, y: int) -> set[TilePosition]:
        # Return all neighbouring positions that are inside the board
        neighbors: set[TilePosition] = set()
        for row in range(y - 1, y + 2):
            for column in range(x - 1, x + 2):
                if (
                    0 <= column <= self._column_count - 1
                    and 0 <= row <= self._row_count - 1
                    and not (row == y and column == x)
                ):
                    neighbors.add(TilePosition(column, row))

        return neighbors

    def _get_neighbors_tiles(self, tile: Tile) -> set[Tile]:
        return {
            self._board[pos.y][pos.x] for pos in self._get_neighbors(tile.x, tile.y)
        }

    def handle_click(self, clicked_tile: TilePosition) -> set[Tile]:
        """Returns the tiles to reveal"""

        # Do nothing if the game is already over
        if self._game_state != GameState.ONGOING:
            return set()

        if not self._is_generated:
            self._generate_board(clicked_tile)

        tile = self._board[clicked_tile.y][clicked_tile.x]

        # Flagged or already revealed tiles can't be revealed
        if tile.is_flagged or tile.is_revealed:
            return set()

        revealed_tiles: set[Tile] = self._reveal_tile(tile)
        if self._check_win():
            self._game_state = GameState.WON

        return revealed_tiles

    def _reveal_tile(self, tile: Tile) -> set[Tile]:
        # Flagged tiles can't be revealed
        if tile.is_flagged:
            return set()

        tile.reveal()
        self._revealed_tiles_count += 1

        revealed_tiles: set[Tile] = {tile}
        if isinstance(tile, MineTile):
            self._game_state = GameState.LOST
        elif isinstance(tile, EmptyTile):
            for neighbor in self._get_neighbors_tiles(tile):
                if not neighbor.is_revealed:
                    revealed_tiles |= self._reveal_tile(neighbor)

        return revealed_tiles

    def toggle_flag(self, clicked_tile: TilePosition) -> bool | None:
        # Do nothing if the game is already over
        if self._game_state != GameState.ONGOING:
            return

        assert self._is_generated, "Right click request without board generated"

        tile: Tile = self._board[clicked_tile.y][clicked_tile.x]
        tile.toggle_flag()

        if tile.is_flagged:
            self._flagged_tiles.add(tile)
        else:
            self._flagged_tiles.remove(tile)

        return tile.is_flagged

    def _check_win(self) -> bool:
        return (
            self._revealed_tiles_count
            == self._row_count * self._column_count - self._mine_count
        )

    @property
    def is_generated(self) -> bool:
        return self._is_generated

    @property
    def state(self) -> GameState:
        return self._game_state

    @property
    def all_mines(self) -> set[MineTile]:
        return self._all_mines

    @property
    def flagged_positions(self) -> set[TilePosition]:
        return {TilePosition(tile.x, tile.y) for tile in self._flagged_tiles}
