from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class TilePosition:
    x: int
    y: int


class Tile(ABC):
    def __init__(self, x: int, y: int) -> None:
        self._x = x
        self._y = y
        self._is_revealed: bool = False
        self.is_flagged: bool = False

    def reveal(self) -> None:
        self._is_revealed = True

    def toggle_flag(self) -> None:
        self.is_flagged = not self.is_flagged

    @abstractmethod
    def get_display_value(self) -> str:
        """Zwraca co wyswietlic na przycisku"""
        pass

    def __eq__(self, other) -> bool:
        if not isinstance(other, Tile):
            return False
        return self._x == other.x and self._y == other.y

    def __hash__(self) -> int:
        return hash((self._x, self._y))

    @property
    def x(self) -> int:
        """Pozwala odczytac x normalnie ale nie zmienic"""
        return self._x

    @property
    def y(self) -> int:
        """Pozwala odczytac y normalnie ale nie zmienic"""
        return self._y

    @property
    def is_revealed(self) -> int:
        """Pozwala odczytac is_revealed normalnie ale nie zmienic"""
        return self._is_revealed


class MineTile(Tile):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)

    def get_display_value(self) -> str:
        return "💣"


class EmptyTile(Tile):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)

    def get_display_value(self) -> str:
        return ""


class NumberTile(Tile):
    def __init__(self, x: int, y: int, value: int) -> None:
        super().__init__(x, y)

        self._value: int = value

    def get_display_value(self) -> str:
        return str(self._value)

    @property
    def value(self) -> int:
        return self._value
