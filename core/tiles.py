class Tile:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.is_revealed: bool = False
        self.is_flagged: bool = False

    def reveal(self):
        self.is_revealed = True

    def toggle_flag(self):
        self.is_flagged = not self.is_flagged


class MineTile(Tile):
    def __init__(self, x: int, y: int):
        super().__init__(x, y)


class EmptyTile(Tile):
    def __init__(self, x: int, y: int):
        super().__init__(x, y)


class NumberTile(Tile):
    def __init__(self, x: int, y: int, value: int):
        super().__init__(x, y)

        self.value: int = value
