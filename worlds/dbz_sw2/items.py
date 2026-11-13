from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from .data import CHARACTER_BITS, MAXIMUM_LEVELS, RANKS, STORIES, STORY_CHARACTERS, Rank, Story

if TYPE_CHECKING:
    from . import DbzSw2World

GAME_NAME = "Dragon Ball Z - Supersonic Warriors 2"
FILLER_ITEM = "Nothing"
MAXIMUM_MODE = "Maximum Mode"
"""Opens Maximum mode on the mode menu, and its Novice rank."""


def level_item(story: Story, level: int) -> str:
    """Item that opens `level` (1-based) of `story` on its map."""
    return f"{story.name} Story - Level {level}"


def level_item_id(story: Story, level: int) -> int:
    return 10_000 + story.record * 100 + level


def character_item_id(character: str) -> int:
    return 20_000 + CHARACTER_BITS[character]


def rank_item(rank: Rank) -> str:
    """Item that makes the rank selectable in Maximum mode (Maximum Mode for Novice)."""
    return MAXIMUM_MODE if rank.index == 0 else f"Maximum {rank.name} Rank"


def maximum_level_item(rank: Rank, level: int) -> str:
    """Item that opens `level` (1-based) of the rank's map."""
    return f"Maximum {rank.name} - Level {level}"


def maximum_level_item_id(rank: Rank, level: int) -> int:
    return 40_000 + rank.index * 100 + level


ITEM_NAME_TO_ID: dict[str, int] = {FILLER_ITEM: 1}
ITEM_NAME_TO_ID |= {level_item(story, level): level_item_id(story, level)
                    for story in STORIES for level in range(1, story.levels + 1)}
ITEM_NAME_TO_ID |= {character: character_item_id(character) for character in CHARACTER_BITS}
ITEM_NAME_TO_ID |= {rank_item(rank): 39_000 + rank.index for rank in RANKS}
ITEM_NAME_TO_ID |= {maximum_level_item(rank, level): maximum_level_item_id(rank, level)
                    for rank in RANKS for level in range(1, MAXIMUM_LEVELS + 1)}
LEVEL_ITEMS: dict[int, tuple[Story, int]] = {level_item_id(story, level): (story, level)
                                             for story in STORIES for level in range(1, story.levels + 1)}
"""Item ID -> (story, level), for the client."""
CHARACTER_ITEMS: dict[int, str] = {character_item_id(character): character for character in CHARACTER_BITS}
"""Item ID -> character, for the client."""
MAXIMUM_LEVEL_ITEMS: dict[int, tuple[Rank, int]] = {maximum_level_item_id(rank, level): (rank, level)
                                                    for rank in RANKS for level in range(1, MAXIMUM_LEVELS + 1)}
"""Item ID -> (rank, level), for the client."""


class DbzSw2Item(Item):
    game = GAME_NAME


def create_item(world: DbzSw2World, name: str) -> DbzSw2Item:
    if name == FILLER_ITEM:
        classification = ItemClassification.filler
    elif name in CHARACTER_BITS and name not in STORY_CHARACTERS:
        classification = ItemClassification.useful  # a fighter more for Maximum mode teams and the other modes
    else:
        classification = ItemClassification.progression
    return DbzSw2Item(name, classification, ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: DbzSw2World) -> None:
    # Level 1 of each story is open from the start, like in the game: its item is not in the pool.
    pool = [create_item(world, level_item(story, level)) for story in STORIES for level in range(2, story.levels + 1)]
    pool += [create_item(world, character) for character in CHARACTER_BITS]
    # Level 1 of a rank is open once the rank can be chosen.
    if world.options.maximum_mode:
        pool += [create_item(world, rank_item(rank)) for rank in RANKS]
        pool += [create_item(world, maximum_level_item(rank, level))
                 for rank in RANKS for level in range(2, MAXIMUM_LEVELS + 1)]
    pool += [create_item(world, FILLER_ITEM)
             for _ in range(len(world.multiworld.get_unfilled_locations(world.player)) - len(pool))]
    world.multiworld.itempool += pool
