from typing import Tuple, List, Set, Optional
import random
from core.tiles import Tile, MineTile, EmptyTile, NumberTile
from dataclasses import dataclass
#
#
# @dataclass
# class SurroundingTiles:
#     top_left: Optional[Tile] = None
#     top: Optional[Tile] = None
#     top_right: Optional[Tile] = None
#     left: Optional[Tile] = None
#     right: Optional[Tile] = None
#     bottom_left: Optional[Tile] = None
#     bottom: Optional[Tile] = None
#     bottom_right: Optional[Tile] = None
#
#     last_assigned: int = 0
#
#     def __post_init__(self):
#         self.tiles = (
#             self.top_left,
#             self.top,
#             self.top_right,
#             self.left,
#             self.right,
#             self.bottom_left,
#             self.bottom,
#             self.bottom_right,
#         )
#
#     def mine_count(self):
#         counter: int = 0
#         for tile in self.tiles:
#             if isinstance(tile, MineTile):
#                 counter += 1
#
#         return counter
#
#     def assign_next_tile(self, tile: Tile):
#         pass


class Board:
    def __init__(self, row_count: int, column_count: int, mine_count: int) -> None:
        self.board: List[List[Tile]] = []

        self.row_count: int = row_count
        self.column_count: int = column_count
        self.mine_count: int = mine_count

        self.is_generated: bool = False

    def generate_board(self, first_tile: Tile) -> None:
        all_tiles: Set[Tuple[int, int]] = {
            (x, y) for y in range(self.row_count) for x in range(self.column_count)
        }

        # Utworzenie zbioru koordynatow komorek, ktore nie moga byc minami, czyli pierwsza kliknieta + te do okola
        safe_tiles: Set[Tuple[int, int]] = self.get_neighbors(
            first_tile.x, first_tile.y
        )
        safe_tiles.add((first_tile.x, first_tile.y))

        # Utworzenie zbioru z mozliwymi polami na miny
        possible_mine_tiles: Set[Tuple[int, int]] = all_tiles - safe_tiles

        # print(possible_mine_tiles)

        # Wybranie losowo komorek na ktorych beda znajdowaly sie miny
        mines = random.sample(list(possible_mine_tiles), self.mine_count)
        # print(mines)

        # Przejscie po wszystkich polach planszy, stworzenie prawidlowego typu pola
        # i dodanie do listy glownej calej planszy - self.board
        for y in range(self.row_count):
            self.board.append([])
            for x in range(self.column_count):
                if (x, y) in mines:
                    self.board[y].append(MineTile(x, y))
                else:
                    number_of_surrounding_mines: int = sum(
                        1 for tile in self.get_neighbors(x, y) if tile in mines
                    )
                    if number_of_surrounding_mines == 0:
                        self.board[y].append(EmptyTile(x, y))
                    else:
                        self.board[y].append(
                            NumberTile(x, y, number_of_surrounding_mines)
                        )

        self.is_generated = True

    def get_neighbors(self, x: int, y: int) -> Set[Tuple[int, int]]:
        # Przejscie po kazdym polu do okola podanych koordynatow i zwrocenie ich jesli nie sa poza wymiarami planszy
        neighbors: Set[Tuple[int, int]] = set()
        for row in range(y - 1, y + 2):
            for column in range(x - 1, x + 2):
                if (
                    0 <= column <= self.column_count - 1
                    and 0 <= row <= self.row_count - 1
                    and not (row == y and column == x)
                ):
                    neighbors.add((column, row))

        return neighbors

    def get_neighbors_tiles(self, tile: Tile) -> Set[Tile]:
        neighbors: Set[Tuple[int, int]] = self.get_neighbors(tile.x, tile.y)

        return {self.board[y][x] for x, y in neighbors}

    def handle_click(self, clicked_tile: Tile) -> Tuple[Set[Tile], bool]:
        # Returns tiles to reveal and if the player lost
        if not self.is_generated:
            self.generate_board(clicked_tile)

        tile = self.board[clicked_tile.y][clicked_tile.x]
        return self.reveal_tile(tile)

    def reveal_tile(self, tile: Tile) -> Tuple[Set[Tile], bool]:
        tile.reveal()

        revealed_tiles: Set[Tile] = {tile}
        lost: bool = False
        if isinstance(tile, MineTile):
            lost = True
        elif isinstance(tile, EmptyTile):
            for neighbor in self.get_neighbors_tiles(tile):
                if not neighbor.is_revealed:
                    # obok pustego pola nie moze byc miny, wiec nie trzeba sprawdzac
                    revealed_tiles |= self.reveal_tile(neighbor)[0]

        return revealed_tiles, lost
