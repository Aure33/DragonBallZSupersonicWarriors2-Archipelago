"""Game data used by the world and the client (research/ram_map.md, research/etude_faisabilite.md)."""
from typing import NamedTuple

from .technique_data import TECHNIQUES

CHARACTER_BITS: dict[str, int] = {
    "Goku (SS)": 0,
    "Gohan (SS2)": 1,
    "Gohan (Teen)": 2,
    "Vegeta (SS)": 3,
    "Trunks (SS)": 4,
    "Gotenks (SS3)": 5,
    "Frieza": 6,
    "Mecha Frieza": 7,
    "Ginyu Force": 8,
    "Dr. Gero": 9,
    "Android #18": 10,
    "Cell (Second Form)": 11,
    "Cell (Complete)": 12,
    "Buu (Good)": 13,
    "Buu (Evil)": 14,
    "Cooler": 15,
    "Metal Cooler": 16,
    "Broly": 17,
    "Tien & Yamcha": 18,
    "Dende": 19,
    "Hercule": 20,
    "Android #17/#16": 21,
    "Babidi": 22,
    "Cell Junior": 23,
    "Zarbon & Dodoria": 24,
    "Bardock": 25,
    "Dabura": 26,
    "Shenron": 27,
}
"""Character unlocked by each bit of the save's character mask (names from the game's "New Character" messages)."""


class Story(NamedTuple):
    name: str
    record: int
    """Index of its record in the save block (order of the scripts in romdata/scene/script.bin)."""
    cells: tuple[int, ...]
    """Map cell (row * 5 + column) of each level, level 1 first (romdata/scene/maptables.bin)."""
    characters: tuple[str, ...] = ()
    """The story shows on the story wheel once one of these characters is unlocked; empty if it shows from the start."""

    @property
    def levels(self) -> int:
        return len(self.cells)


STORIES: tuple[Story, ...] = (
    Story("Goku", 0, (0, 5, 6, 7, 8, 9, 11, 16, 1, 12, 17, 3, 14, 19)),
    Story("Gohan", 1, (0, 5, 6, 7, 8, 9, 1, 10, 15, 16, 12, 17)),
    Story("Krillin", 2, (5, 6, 7, 8, 9, 0, 3, 4, 13, 14)),
    Story("Piccolo", 3, (0, 5, 6, 7, 8, 9, 11, 13, 18, 19, 14)),
    Story("Vegeta", 4, (0, 5, 6, 7, 8, 9, 11, 16, 2, 3)),
    Story("Trunks", 5, (0, 5, 6, 7, 8, 9, 1, 11, 16, 12)),
    Story("Gotenks", 6, (0, 5, 6, 7, 8, 9, 10, 15, 12, 13)),
    Story("Ginyu", 7, (0, 5, 6, 10, 15, 16, 11, 12, 13, 14), ("Ginyu Force",)),
    Story("Frieza", 8, (5, 6, 7, 8, 9, 1, 2, 13, 14), ("Frieza",)),
    Story("Dr. Gero", 9, (0, 1, 2, 3, 7, 12, 17, 18, 19), ("Dr. Gero",)),
    Story("Android #18", 10, (0, 5, 6, 7, 8, 9, 10, 15, 16), ("Android #18",)),
    Story("Cell", 11, (0, 5, 6, 7, 8, 9, 1, 12, 17, 11), ("Cell (Second Form)", "Cell (Complete)")),
    Story("Buu", 12, (0, 5, 6, 7, 8, 9, 11, 12, 17), ("Buu (Good)", "Buu (Evil)")),
    Story("Cooler", 13, (0, 5, 6, 7, 10, 11, 12, 1, 2, 3, 4), ("Cooler",)),
    Story("Broly", 14, (5, 6, 7, 8, 9, 0, 1, 2, 12, 17, 18), ("Broly",)),
)
"""Names as on the story wheel. Each level's cell is the map record holding its scenes (10000 + n before the fight,
11000 + n after); level counts match the save, where the unused level slots hold 5."""
GOKU = STORIES[0]

STORY_CHARACTERS: tuple[str, ...] = tuple(name for story in STORIES for name in story.characters)
"""Characters that open a story (all characters are items; these ones are progression)."""


class Technique(NamedTuple):
    story: Story
    bit: int
    """Bit of the story record's technique mask, set by the game when the technique is learned."""
    name: str
    level: int
    """Level to start (the scene before its fight teaches it) or to win (the scene after it, or the ending it leads
    to): either way, the level must be open."""


STORY_TECHNIQUES: tuple[Technique, ...] = tuple(Technique(STORIES[record], bit, name, level)
                                               for record, bit, name, level in TECHNIQUES)
"""72 of the 76 techniques: the 4 others are learned in "what if" scenes, which only play when a condition of the
fight is met (not known yet)."""


class Rank(NamedTuple):
    """A difficulty of Maximum mode: a map of MAXIMUM_LEVELS levels."""

    name: str
    index: int
    """0 Novice, 1 Hard, 2 Mania: index of its progress byte in the save, and value of ram.MAXIMUM_RANK on its map."""
    cells: tuple[int, ...]
    """Map cell (row * 5 + column) of each level, level 1 first."""


MAXIMUM_LEVELS = 20
RANKS: tuple[Rank, ...] = (
    Rank("Novice", 0, (0, 5, 10, 15, 16, 11, 6, 1, 2, 7, 12, 17, 18, 13, 8, 3, 4, 9, 14, 19)),
    Rank("Hard", 1, (0, 1, 2, 3, 4, 9, 8, 7, 6, 5, 10, 11, 12, 13, 14, 19, 18, 17, 16, 15)),
    Rank("Mania", 2, (0, 1, 2, 3, 4, 9, 14, 19, 18, 17, 16, 15, 10, 5, 6, 7, 8, 13, 12, 11)),
)
"""Novice and Hard cells from romdata/scene/maptables.bin (max_maptable_a/b.tbl), Mania cells read on screen (the
"LEVEL n" label of each cell): research/story_data.md."""
