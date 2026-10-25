from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Location, Region
from worlds.generic.Rules import set_rule

from .data import STORIES, Story
from .items import GAME_NAME, level_item

if TYPE_CHECKING:
    from . import DbzSw2World


def level_location(story: Story, level: int) -> str:
    """Location checked when `level` (1-based) of `story` is won."""
    return f"{story.name} Story - Level {level} Cleared"


def level_location_id(story: Story, level: int) -> int:
    return 10_000 + story.record * 100 + level


LOCATION_NAME_TO_ID: dict[str, int] = {level_location(story, level): level_location_id(story, level)
                                       for story in STORIES for level in range(1, story.levels + 1)}
LEVEL_LOCATIONS: dict[int, tuple[Story, int]] = {level_location_id(story, level): (story, level)
                                                 for story in STORIES for level in range(1, story.levels + 1)}
"""Location ID -> (story, level), for the client."""


class DbzSw2Location(Location):
    game = GAME_NAME


def create_all_locations(world: DbzSw2World) -> None:
    menu = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions.append(menu)
    for story in STORIES:
        for level in range(1, story.levels + 1):
            name = level_location(story, level)
            location = DbzSw2Location(world.player, name, LOCATION_NAME_TO_ID[name], menu)
            menu.locations.append(location)


def set_all_rules(world: DbzSw2World) -> None:
    # A level is played once it is open: level 1 always is, the others when their item is received.
    for story in STORIES:
        for level in range(2, story.levels + 1):
            set_rule(world.get_location(level_location(story, level)),
                     lambda state, item=level_item(story, level): state.has(item, world.player))
    goal = STORIES[0]
    world.multiworld.completion_condition[world.player] = (
        lambda state: state.can_reach_location(level_location(goal, goal.levels), world.player))
