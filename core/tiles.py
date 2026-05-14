class Tile:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y


class MineTile(Tile):
    def __init__(self, x: int, y: int):
        super().__init__(x, y)


class EmptyTile(Tile):
    def __init__(self, x: int, y: int):
        super().__init__(x, y)


class NumberTile(Tile):
    def __init__(self, x: int, y: int, surrounding_mines_count: int):
        super().__init__(x, y)

        self.surrounding_mines_count: int = surrounding_mines_count
