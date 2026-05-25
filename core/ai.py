from core.tiles import TilePosition
from typing import Set, List, Optional


class Sentence:
    def __init__(self, tiles: Set[TilePosition], mine_count: int) -> None:
        self._tiles = tiles.copy()
        self._mine_count = mine_count

    def mark_mine(self, tile: TilePosition) -> None:
        if tile in self._tiles:
            self._tiles.remove(tile)
            self._mine_count -= 1

    def mark_safe(self, tile: TilePosition) -> None:
        if tile in self._tiles:
            self._tiles.remove(tile)

    def mines(self) -> Set[TilePosition]:
        if self._mine_count == len(self._tiles):
            return self._tiles.copy()
        return set()

    def safes(self) -> Set[TilePosition]:
        if self._mine_count == 0:
            return self._tiles.copy()
        return set()

    def __eq__(self, other) -> bool:
        if not isinstance(other, Sentence):
            return False

        return self._tiles == other.tiles and self._mine_count == other.mine_count

    def __repr__(self) -> str:
        return f"Tiles: {self._tiles}\nMine Count: {self._mine_count}"

    @property
    def tiles(self) -> Set[TilePosition]:
        return self._tiles

    @property
    def mine_count(self) -> int:
        return self._mine_count


class MinesweeperAI:
    def __init__(self, height: int, width: int, total_mines: int) -> None:
        self.height = height
        self.width = width

        # for probability later
        self.total_mines = total_mines

        self.revealed_tiles: Set[TilePosition] = set()
        self.mines: Set[TilePosition] = set()
        self.safes: Set[TilePosition] = set()

        self.knowledge: List[Sentence] = []

    def add_knowledge(self, tile: TilePosition, neighboring_mine_count: int) -> None:
        self._mark_safe(tile)
        self.revealed_tiles.add(tile)

        neighboring_tiles: Set[TilePosition] = set()
        for y in range(tile.y - 1, tile.y + 2):
            for x in range(tile.x - 1, tile.x + 2):
                if (
                    (y == tile.y and x == tile.x)
                    or not (0 <= y < self.height)
                    or not (0 <= x < self.width)
                ):
                    continue

                new_tile = TilePosition(x, y)
                if new_tile in self.mines:
                    neighboring_mine_count -= 1
                elif new_tile not in self.safes:
                    neighboring_tiles.add(new_tile)

        if neighboring_tiles:
            new_sentence = Sentence(neighboring_tiles, neighboring_mine_count)
            if new_sentence not in self.knowledge:
                self.knowledge.append(new_sentence)

        self._process_knowledge()

    def _process_knowledge(self) -> None:
        found: bool = True

        while found:
            found = False

            self.knowledge = [
                sentence for sentence in self.knowledge if len(sentence.tiles) > 0
            ]

            discovered_mines: Set[TilePosition] = set()
            discovered_safes: Set[TilePosition] = set()
            for sentence in self.knowledge:
                if mines := sentence.mines():
                    discovered_mines |= mines
                    found = True

                if safes := sentence.safes():
                    discovered_safes |= safes
                    found = True

            for mine in discovered_mines:
                self._mark_mine(mine)
            for safe in discovered_safes:
                self._mark_safe(safe)

            if not found:
                for s1 in self.knowledge:
                    for s2 in self.knowledge:
                        if s1 == s2:
                            continue

                        if s2.tiles.issubset(s1.tiles):
                            assert s1.tiles != s2.tiles, (
                                f"Got sentences with same tiles, but different mine counts!!! {s1}, {s2}"
                            )
                            new_sentence = Sentence(
                                s1.tiles - s2.tiles, s1.mine_count - s2.mine_count
                            )
                            if new_sentence not in self.knowledge:
                                self.knowledge.append(new_sentence)
                                found = True
                                break
                    if found:
                        break

    def _mark_safe(self, tile: TilePosition) -> None:
        if tile in self.safes:
            return

        self.safes.add(tile)

        for sentence in self.knowledge:
            sentence.mark_safe(tile)

    def _mark_mine(self, tile: TilePosition) -> None:
        if tile in self.mines:
            return

        self.mines.add(tile)

        for sentence in self.knowledge:
            sentence.mark_mine(tile)

    def make_safe_move(self) -> Optional[TilePosition]:
        for tile in self.safes:
            if tile not in self.revealed_tiles:
                return tile

        return None

    def flag_mine(self, flagged_tiles: Set[TilePosition]) -> Optional[TilePosition]:
        for tile in self.mines:
            if tile not in flagged_tiles:
                return tile

        return None
