from typing import Tuple, List, Set, Optional
import random
from core.tiles import Tile, MineTile, EmptyTile, NumberTile


class Board:
    def __init__(self, row_count: int, column_count: int, mine_count: int) -> None:
        self.board: List[List[Tile]] = []

        self.row_count: int = row_count
        self.column_count: int = column_count
        self.mine_count: int = mine_count

        self.is_generated: bool = False

        self.flagged_tiles: Set[Tile] = set()
        self.revealed_tiles_count: int = 0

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
        """
        Zwraca pola do odkrycia oraz czy gracz przegral (kliknal na mine)
        """

        # Jesli plansza nie jest jeszcze wygenerowana (pierwszy ruch gracza) to wygeneruj
        if not self.is_generated:
            self.generate_board(clicked_tile)

        tile = self.board[clicked_tile.y][clicked_tile.x]

        # Jesli pole jest oflagowane, nie mozna go odkryc
        if tile.is_flagged:
            return set(), False

        return self.reveal_tile(tile)

    def reveal_tile(self, tile: Tile) -> Tuple[Set[Tile], bool]:
        tile.reveal()
        self.revealed_tiles_count += 1
        # if thats true - player won
        if (
            self.revealed_tiles_count
            == self.row_count * self.column_count - self.mine_count
        ):
            pass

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

    def toggle_flag(self, clicked_tile: Tile) -> bool:
        # nie powinno to byc mozliwe zeby ta metoda zostala wywolana przed wygenerowaniem planszy
        assert self.is_generated, "Right click request without board generated"

        tile = self.board[clicked_tile.y][clicked_tile.x]
        tile.toggle_flag()

        if tile.is_flagged:
            self.flagged_tiles.add(tile)
            # Return if won or set self.won to true?
            self.check_win()
        else:
            self.flagged_tiles.remove(tile)

        return tile.is_flagged

    def check_win(self) -> bool:
        # Also check for if all are revealed
        if len(self.flagged_tiles) != self.mine_count:
            return False

        for tile in self.flagged_tiles:
            if not isinstance(tile, MineTile):
                return False

        return True
