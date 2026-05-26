from typing import Tuple, List, Set, Optional
import random
from core.constants import GameState
from core.tiles import Tile, MineTile, EmptyTile, NumberTile, TilePosition


class Board:
    def __init__(self, row_count: int, column_count: int, mine_count: int) -> None:
        self._board: List[List[Tile]] = []

        self._row_count: int = row_count
        self._column_count: int = column_count
        self._mine_count: int = mine_count

        self._is_generated: bool = False
        self._state = GameState.ONGOING

        self._all_mines: Set[MineTile] = set()
        self._flagged_tiles: Set[Tile] = set()
        self._revealed_tiles_count: int = 0

    def _generate_board(self, first_tile: TilePosition) -> None:
        all_tiles: Set[Tuple[int, int]] = {
            (x, y) for y in range(self._row_count) for x in range(self._column_count)
        }

        # Utworzenie zbioru koordynatow komorek, ktore nie moga byc minami, czyli pierwsza kliknieta + te do okola
        safe_tiles: Set[Tuple[int, int]] = self._get_neighbors(
            first_tile.x, first_tile.y
        )
        safe_tiles.add((first_tile.x, first_tile.y))

        # Utworzenie zbioru z mozliwymi polami na miny
        possible_mine_tiles: Set[Tuple[int, int]] = all_tiles - safe_tiles

        # Wybranie losowo komorek na ktorych beda znajdowaly sie miny
        mines = random.sample(list(possible_mine_tiles), self._mine_count)

        # Przejscie po wszystkich polach planszy, stworzenie prawidlowego typu pola
        # i dodanie do listy glownej calej planszy - self.board
        for y in range(self._row_count):
            self._board.append([])
            for x in range(self._column_count):
                if (x, y) in mines:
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

    def _get_neighbors(self, x: int, y: int) -> Set[Tuple[int, int]]:
        # Przejscie po kazdym polu do okola podanych koordynatow i zwrocenie ich jesli nie sa poza wymiarami planszy
        neighbors: Set[Tuple[int, int]] = set()
        for row in range(y - 1, y + 2):
            for column in range(x - 1, x + 2):
                if (
                    0 <= column <= self._column_count - 1
                    and 0 <= row <= self._row_count - 1
                    and not (row == y and column == x)
                ):
                    neighbors.add((column, row))

        return neighbors

    def _get_neighbors_tiles(self, tile: Tile) -> Set[Tile]:
        neighbors: Set[Tuple[int, int]] = self._get_neighbors(tile.x, tile.y)

        return {self._board[y][x] for x, y in neighbors}

    def handle_click(self, clicked_tile: TilePosition) -> Set[Tile]:
        """
        Zwraca pola do odkrycia oraz czy gracz przegral (kliknal na mine)
        """

        # Jezeli gra jest just skonczona, nie wykonuj tej funkcji
        if self._state != GameState.ONGOING:
            return set()

        # Jesli plansza nie jest jeszcze wygenerowana (pierwszy ruch gracza) to wygeneruj
        if not self._is_generated:
            self._generate_board(clicked_tile)

        tile = self._board[clicked_tile.y][clicked_tile.x]

        # Jesli pole jest oflagowane albo juz odkryte, nie mozna go odkryc
        if tile.is_flagged or tile.is_revealed:
            return set()

        revealed_tiles = self._reveal_tile(tile)
        if self._check_win():
            self._state = GameState.WON

        return revealed_tiles

    def _reveal_tile(self, tile: Tile) -> Set[Tile]:
        # Jesli pole jest oflagowane, nie mozna go odkryc
        if tile.is_flagged:
            return set()

        tile.reveal()
        self._revealed_tiles_count += 1

        revealed_tiles: Set[Tile] = {tile}
        if isinstance(tile, MineTile):
            self._state = GameState.LOST
        elif isinstance(tile, EmptyTile):
            for neighbor in self._get_neighbors_tiles(tile):
                if not neighbor.is_revealed:
                    revealed_tiles |= self._reveal_tile(neighbor)

        return revealed_tiles

    def toggle_flag(self, clicked_tile: TilePosition) -> Optional[bool]:
        # Jezeli gra jest just skonczona, nie wykonuj tej funkcji
        if self._state != GameState.ONGOING:
            return

        # nie powinno to byc mozliwe zeby ta metoda zostala wywolana przed wygenerowaniem planszy
        assert self._is_generated, "Right click request without board generated"

        tile = self._board[clicked_tile.y][clicked_tile.x]
        tile.toggle_flag()

        if tile.is_flagged:
            self._flagged_tiles.add(tile)
        else:
            self._flagged_tiles.remove(tile)

        return tile.is_flagged

    def _check_win(self) -> bool:
        if (
            self._revealed_tiles_count
            == self._row_count * self._column_count - self._mine_count
        ):
            return True

        return False

    @property
    def is_generated(self) -> bool:
        """Pozwala odczytac is_generated normalnie ale nie zmienic"""
        return self._is_generated

    @property
    def state(self) -> GameState:
        """Pozwala odczytac state normalnie ale nie zmienic"""
        return self._state

    @property
    def all_mines(self) -> Set[MineTile]:
        """Pozwala odczytac all_mines normalnie ale nie zmienic"""
        return self._all_mines

    @property
    def flagged_positions(self) -> Set[TilePosition]:
        return {TilePosition(tile.x, tile.y) for tile in self._flagged_tiles}
