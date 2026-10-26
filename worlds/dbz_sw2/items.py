from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from .data import CHARACTER_BITS, STORIES, STORY_CHARACTERS, Story

if TYPE_CHECKING:
    from . import DbzSw2World

GAME_NAME = "Dragon Ball Z - Supersonic Warriors 2"
FILLER_ITEM = "Nothing"


def level_item(story: Story, level: int) -> str:
    """Item that opens `level` (1-based) of `story` on its map."""
    return f"{story.name} Story - Level {level}"


def level_item_id(story: Story, level: int) -> int:
    return 10_000 + story.record * 100 + level


def character_item_id(character: str) -> int:
    return 20_000 + CHARACTER_BITS[character]


ITEM_NAME_TO_ID: dict[str, int] = {FILLER_ITEM: 1}
ITEM_NAME_TO_ID |= {level_item(story, level): level_item_id(story, level)
                    for story in STORIES for level in range(1, story.levels + 1)}
ITEM_NAME_TO_ID |= {character: character_item_id(character) for character in STORY_CHARACTERS}
LEVEL_ITEMS: dict[int, tuple[Story, int]] = {level_item_id(story, level): (story, level)
                                             for story in STORIES for level in range(1, story.levels + 1)}
"""Item ID -> (story, level), for the client."""
CHARACTER_ITEMS: dict[int, str] = {character_item_id(character): character for character in STORY_CHARACTERS}
"""Item ID -> character, for the client."""


class DbzSw2Item(Item):
    game = GAME_NAME


def create_item(world: DbzSw2World, name: str) -> DbzSw2Item:
    classification = ItemClassification.filler if name == FILLER_ITEM else ItemClassification.progression
    return DbzSw2Item(name, classification, ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: DbzSw2World) -> None:
    # Level 1 of each story is open from the start, like in the game: its item is not in the pool.
    pool = [create_item(world, level_item(story, level)) for story in STORIES for level in range(2, story.levels + 1)]
    pool += [create_item(world, character) for character in STORY_CHARACTERS]
    pool += [create_item(world, FILLER_ITEM)
             for _ in range(len(world.multiworld.get_unfilled_locations(world.player)) - len(pool))]
    world.multiworld.itempool += pool
