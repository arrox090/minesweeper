import math
from collections import defaultdict

from core.constants import TileType
from core.tiles import TilePosition


class Sentence:
    def __init__(self, tiles: set[TilePosition], mine_count: int) -> None:
        self._tiles = tiles.copy()
        self._mine_count = mine_count

    def mark_mine(self, tile: TilePosition) -> None:
        if tile in self._tiles:
            self._tiles.remove(tile)
            self._mine_count -= 1

    def mark_safe(self, tile: TilePosition) -> None:
        if tile in self._tiles:
            self._tiles.remove(tile)

    def mines(self) -> set[TilePosition]:
        if self._mine_count == len(self._tiles):
            return self._tiles.copy()
        return set()

    def safes(self) -> set[TilePosition]:
        if self._mine_count == 0:
            return self._tiles.copy()
        return set()

    def unmark_mine(self, tile: TilePosition) -> None:
        if tile not in self._tiles:
            self._tiles.add(tile)
            self._mine_count += 1

    def unmark_safe(self, tile: TilePosition) -> None:
        self._tiles.add(tile)

    def copy(self) -> "Sentence":
        return Sentence(self._tiles.copy(), self._mine_count)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Sentence):
            return False

        return self._tiles == other.tiles and self._mine_count == other.mine_count

    def __repr__(self) -> str:
        return f"Tiles: {self._tiles}\nMine Count: {self._mine_count}"

    @property
    def tiles(self) -> set[TilePosition]:
        return self._tiles

    @property
    def mine_count(self) -> int:
        return self._mine_count


class MinesweeperAI:
    def __init__(
        self, row_count: int, column_count: int, total_mines: int, advanced_mode: bool
    ) -> None:
        self._row_count: int = row_count
        self._column_count: int = column_count

        # Advanced AI
        self._total_mines: int = total_mines
        self._total_mines_left: int = total_mines
        self._total_frontier_mines: int = 0
        self._total_valid_mine_placements: int = 0
        self._tile_possible_mines: dict[TilePosition, int] = {}
        self._tile_sentence_map: dict[TilePosition, list[Sentence]] = defaultdict(list)
        self._dark_tile_mine_probability: float = 0
        self._probability_map: dict[TilePosition, float] = {}
        self._probability_calculations_stop_requested: bool = False
        self._advanced_mode: bool = advanced_mode

        self._revealed_tiles: set[TilePosition] = set()
        self._mines: set[TilePosition] = set()
        self._safes: set[TilePosition] = set()

        self._knowledge: list[Sentence] = []

    # LOGIC-BASED AI
    def add_knowledge(self, tile: TilePosition, neighboring_mine_count: int) -> None:
        self._mark_safe(tile)
        self._revealed_tiles.add(tile)

        neighboring_tiles: set[TilePosition] = set()
        for y in range(tile.y - 1, tile.y + 2):
            for x in range(tile.x - 1, tile.x + 2):
                if (
                    (y == tile.y and x == tile.x)
                    or not (0 <= y < self._row_count)
                    or not (0 <= x < self._column_count)
                ):
                    continue

                new_tile = TilePosition(x, y)
                if new_tile in self._mines:
                    neighboring_mine_count -= 1
                elif new_tile not in self._safes:
                    neighboring_tiles.add(new_tile)

        if neighboring_tiles:
            new_sentence = Sentence(neighboring_tiles, neighboring_mine_count)
            if new_sentence not in self._knowledge:
                self._knowledge.append(new_sentence)

        self._process_knowledge()

    def _process_knowledge(self) -> None:
        found: bool = True

        while found:
            found = False

            self._knowledge = [
                sentence for sentence in self._knowledge if len(sentence.tiles) > 0
            ]

            discovered_mines: set[TilePosition] = set()
            discovered_safes: set[TilePosition] = set()
            for sentence in self._knowledge:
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
                for s1 in self._knowledge:
                    for s2 in self._knowledge:
                        if s1 == s2:
                            continue

                        if s2.tiles.issubset(s1.tiles):
                            assert s1.tiles != s2.tiles, (
                                f"Got sentences with same tiles, but different mine counts!!! {s1}, {s2}"
                            )
                            new_sentence = Sentence(
                                s1.tiles - s2.tiles, s1.mine_count - s2.mine_count
                            )
                            if new_sentence not in self._knowledge:
                                self._knowledge.append(new_sentence)
                                found = True
                                break
                    if found:
                        break

    def _mark_safe(self, tile: TilePosition) -> None:
        if tile in self._safes:
            return

        self._safes.add(tile)

        for sentence in self._knowledge:
            sentence.mark_safe(tile)

    def _mark_mine(self, tile: TilePosition) -> None:
        if tile in self._mines:
            return

        self._mines.add(tile)

        for sentence in self._knowledge:
            sentence.mark_mine(tile)

    def get_safe(self) -> TilePosition | None:
        for tile in self._safes:
            if tile not in self._revealed_tiles:
                return tile

        if self._advanced_mode:
            for tile, probability in self._probability_map.items():
                if probability == 0:
                    return tile

        return None

    def get_mine(self, flagged_tiles: set[TilePosition]) -> TilePosition | None:
        for tile in self._mines:
            if tile not in flagged_tiles:
                return tile

        if self._advanced_mode:
            for tile, probability in self._probability_map.items():
                if probability == 1 and tile not in flagged_tiles:
                    return tile

        return None

    # PROBABILITY-BASED AI
    def _get_frontier(self) -> set[TilePosition]:
        neighboring_unrevealed_tiles: set[TilePosition] = set()

        for sentence in self._knowledge:
            for tile in sentence.tiles:
                neighboring_unrevealed_tiles.add(tile)

        return (
            neighboring_unrevealed_tiles
            - self._mines
            - self._safes
            - self._revealed_tiles
        )

    def _get_dark_tiles(self) -> set[TilePosition]:
        all_tiles: set[TilePosition] = {
            TilePosition(x, y)
            for y in range(self._row_count)
            for x in range(self._column_count)
        }
        known_tiles: set[TilePosition] = (
            self._revealed_tiles | self._mines | self._safes | set(self._frontier)
        )

        return all_tiles - known_tiles

    def _calculate_dark_tile_probability(self) -> None:
        dark_tiles: set[TilePosition] = self._get_dark_tiles()
        if dark_tiles:
            frontier_avg_mines: float = 0
            if self._total_valid_mine_placements > 0:
                frontier_avg_mines = (
                    self._total_frontier_mines / self._total_valid_mine_placements
                )
            val: float = round(
                (self._total_mines - len(self._mines) - frontier_avg_mines)
                / len(dark_tiles),
                2,
            )
            self._dark_tile_mine_probability = max(0, val)

    def calculate_probabilities(self) -> None:
        self._frontier: list[TilePosition] = list(self._get_frontier())
        self._total_frontier_mines = 0
        self._total_valid_mine_placements = 0
        self._dark_tile_mine_probability = 0

        # Every tile next to a revealed number is already known to be a mine or safe
        if not self._frontier:
            self._calculate_dark_tile_probability()
            return

        knowledge_copy: list[Sentence] = [
            sentence.copy() for sentence in self._knowledge
        ]
        self._tile_sentence_map = defaultdict(list)
        for sentence in knowledge_copy:
            for tile in sentence.tiles:
                self._tile_sentence_map[tile].append(sentence)

        self._tile_possible_mines = {tile: 0 for tile in self._frontier}

        self._total_mines_left = self._total_mines - len(self._mines)
        self._backtrack(0, {})
        if self._probability_calculations_stop_requested:
            return  # Cancelled: keep the previous map

        self._probability_map = {}
        if self._total_valid_mine_placements > 0:
            for tile, mine_count in self._tile_possible_mines.items():
                self._probability_map[tile] = round(
                    mine_count / self._total_valid_mine_placements, 2
                )
                self._total_frontier_mines += mine_count

        self._calculate_dark_tile_probability()

    def _backtrack(
        self,
        tile_index: int,
        tile_status_map: dict[TilePosition, TileType],
    ) -> None:
        if self._probability_calculations_stop_requested:
            return

        if tile_index == len(self._frontier):
            mines_counted: int = sum(
                tile_type.value for tile_type in tile_status_map.values()
            )
            total_dark_tiles: int = len(self._get_dark_tiles())

            if (
                mines_counted <= self._total_mines_left
                and total_dark_tiles >= self._total_mines_left - mines_counted
            ):
                mines_in_dark: int = self._total_mines_left - mines_counted

                # Number of ways to place mines_in_dark mines on total_dark_tiles tiles
                ways: int = math.comb(total_dark_tiles, mines_in_dark)

                for tile, tile_type in tile_status_map.items():
                    self._tile_possible_mines[tile] += tile_type.value * ways

                self._total_valid_mine_placements += ways
            return

        tile: TilePosition = self._frontier[tile_index]

        self._check_correctness_for_tile_type(
            tile, tile_index, tile_status_map, TileType.MINE
        )
        self._check_correctness_for_tile_type(
            tile, tile_index, tile_status_map, TileType.SAFE
        )

    def _check_correctness_for_tile_type(
        self,
        tile: TilePosition,
        tile_index: int,
        tile_status_map: dict[TilePosition, TileType],
        tile_type: TileType,
    ) -> None:
        if self._check_knowledge_correctness(tile, tile_type):
            tile_status_map[tile] = tile_type
            self._backtrack(tile_index + 1, tile_status_map)

        for sentence in self._tile_sentence_map[tile]:
            if tile_type == TileType.MINE:
                sentence.unmark_mine(tile)
            else:
                sentence.unmark_safe(tile)

    def _check_knowledge_correctness(
        self, tile: TilePosition, tile_type: TileType
    ) -> bool:
        tile_knowledge = self._tile_sentence_map[tile]
        for sentence in tile_knowledge:
            if tile_type == TileType.MINE:
                sentence.mark_mine(tile)
                if sentence.mine_count < 0:
                    return False
            else:
                sentence.mark_safe(tile)
                if sentence.mine_count > len(sentence.tiles):
                    return False
        return True

    def request_probability_calculations_stop(self) -> None:
        self._probability_calculations_stop_requested = True

    def clear_probability_calculations_stop_request(self) -> None:
        self._probability_calculations_stop_requested = False

    @property
    def safes(self) -> set[TilePosition]:
        all_safes: set[TilePosition] = set()
        for tile in self._safes:
            if tile not in self._revealed_tiles:
                all_safes.add(tile)

        return all_safes

    @property
    def mines(self) -> set[TilePosition]:
        all_mines: set[TilePosition] = set()
        for tile in self._mines:
            if tile not in self._revealed_tiles:
                all_mines.add(tile)

        return all_mines

    @property
    def probability_map(self) -> dict[TilePosition, float]:
        return self._probability_map

    @property
    def dark_tile_mine_probability(self) -> float:
        return self._dark_tile_mine_probability
