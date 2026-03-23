from typing import Tuple, List
import random


class Board(list):
    def __init__(self, row_count: int, column_count: int, mine_count: int) -> None:
        super().__init__()

        self.row_count: int = row_count
        self.column_count: int = column_count
        self.mine_count: int = mine_count

        self.generate_board()

    def generate_board(self) -> None:
        possible_mine_spots: List[Tuple[int, int]] = [
            (x, y) for y in range(self.row_count) for x in range(self.column_count)
        ]
        # print(possible_mine_spots)
        print(random.sample(possible_mine_spots, self.mine_count))
