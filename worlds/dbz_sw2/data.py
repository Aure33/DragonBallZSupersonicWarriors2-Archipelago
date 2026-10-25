"""Game data used by the world and the client (research/ram_map.md, research/etude_faisabilite.md)."""
from typing import NamedTuple


class Story(NamedTuple):
    name: str
    record: int
    """Index of its record in the save block (order of the scripts in romdata/scene/script.bin)."""
    cells: tuple[int, ...]
    """Map cell (row * 5 + column) of each level, level 1 first (romdata/scene/maptables.bin)."""

    @property
    def levels(self) -> int:
        return len(self.cells)


GOKU = Story("Goku", 0, (0, 5, 6, 7, 8, 9, 11, 16, 1, 12, 17, 3, 14, 19))

STORIES: tuple[Story, ...] = (GOKU,)
