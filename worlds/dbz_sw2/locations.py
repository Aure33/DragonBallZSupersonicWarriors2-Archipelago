from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import CollectionState, Location, Region
from worlds.generic.Rules import set_rule

from .data import GOKU, MAXIMUM_LEVELS, RANKS, STORIES, STORY_TECHNIQUES, Rank, Story, Technique
from .items import GAME_NAME, MAXIMUM_MODE, level_item, maximum_level_item, rank_item
from .options import Goal

if TYPE_CHECKING:
    from . import DbzSw2World


def level_location(story: Story, level: int) -> str:
    """Location checked when `level` (1-based) of `story` is won."""
    return f"{story.name} Story - Level {level} Cleared"


def level_location_id(story: Story, level: int) -> int:
    return 10_000 + story.record * 100 + level


def technique_location(technique: Technique) -> str:
    """Location checked when the technique is learned."""
    return f"{technique.story.name} Story - Learn {technique.name}"


def technique_location_id(technique: Technique) -> int:
    return 30_000 + technique.story.record * 100 + technique.bit


def maximum_level_location(rank: Rank, level: int) -> str:
    """Location checked when `level` (1-based) of the rank's map is won."""
    return f"Maximum {rank.name} - Level {level} Cleared"


def maximum_level_location_id(rank: Rank, level: int) -> int:
    return 40_000 + rank.index * 100 + level


LOCATION_NAME_TO_ID: dict[str, int] = {level_location(story, level): level_location_id(story, level)
                                       for story in STORIES for level in range(1, story.levels + 1)}
LOCATION_NAME_TO_ID |= {technique_location(technique): technique_location_id(technique)
                        for technique in STORY_TECHNIQUES}
LOCATION_NAME_TO_ID |= {maximum_level_location(rank, level): maximum_level_location_id(rank, level)
                        for rank in RANKS for level in range(1, MAXIMUM_LEVELS + 1)}
LEVEL_LOCATIONS: dict[int, tuple[Story, int]] = {level_location_id(story, level): (story, level)
                                                 for story in STORIES for level in range(1, story.levels + 1)}
"""Location ID -> (story, level), for the client."""
TECHNIQUE_LOCATIONS: dict[int, Technique] = {technique_location_id(technique): technique
                                             for technique in STORY_TECHNIQUES}
"""Location ID -> technique, for the client."""


def goal_stories(goal: int) -> tuple[Story, ...]:
    """Stories whose last level must be won, for the value of the Goal option."""
    if goal == Goal.option_maximum_mania:
        return ()
    return (GOKU,) if goal == Goal.option_goku_story else STORIES


def goal_locations(goal: int) -> list[str]:
    if goal == Goal.option_maximum_mania:
        return [maximum_level_location(RANKS[-1], MAXIMUM_LEVELS)]
    return [level_location(story, story.levels) for story in goal_stories(goal)]


def goal_count(goal: int, stories_required: int) -> int:
    """How many of goal_locations() must be done: all of them, or stories_required stories with all_stories."""
    return min(stories_required, len(STORIES)) if goal == Goal.option_all_stories else len(goal_locations(goal))


class DbzSw2Location(Location):
    game = GAME_NAME


def create_all_locations(world: DbzSw2World) -> None:
    menu = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions.append(menu)
    names = [level_location(story, level) for story in STORIES for level in range(1, story.levels + 1)]
    names += [technique_location(technique) for technique in STORY_TECHNIQUES]
    if world.options.maximum_mode:
        names += [maximum_level_location(rank, level) for rank in RANKS for level in range(1, MAXIMUM_LEVELS + 1)]
    for name in names:
        menu.locations.append(DbzSw2Location(world.player, name, LOCATION_NAME_TO_ID[name], menu))


def can_play(state: CollectionState, player: int, story: Story, level: int) -> bool:
    """A level is played once it is open (level 1 always is, the others when their item is received) and its story
    shows on the story wheel (from the start, or once one of its characters is received)."""
    return ((level == 1 or state.has(level_item(story, level), player))
            and (not story.characters or state.has_any(story.characters, player)))


def can_play_maximum(state: CollectionState, player: int, rank: Rank, level: int) -> bool:
    """A Maximum level is played once the mode is open, its rank can be chosen, and the level is open (level 1 always
    is, the others when their item is received)."""
    return (state.has_all({MAXIMUM_MODE, rank_item(rank)}, player)
            and (level == 1 or state.has(maximum_level_item(rank, level), player)))


def set_all_rules(world: DbzSw2World) -> None:
    for story in STORIES:
        for level in range(1, story.levels + 1):
            set_rule(world.get_location(level_location(story, level)),
                     lambda state, story=story, level=level: can_play(state, world.player, story, level))
    for technique in STORY_TECHNIQUES:
        set_rule(world.get_location(technique_location(technique)),
                 lambda state, technique=technique: can_play(state, world.player, technique.story, technique.level))
    for rank in RANKS if world.options.maximum_mode else ():
        for level in range(1, MAXIMUM_LEVELS + 1):
            set_rule(world.get_location(maximum_level_location(rank, level)),
                     lambda state, rank=rank, level=level: can_play_maximum(state, world.player, rank, level))
    goal = goal_locations(world.options.goal.value)
    count = goal_count(world.options.goal.value, world.options.stories_required.value)
    world.multiworld.completion_condition[world.player] = (
        lambda state: sum(state.can_reach_location(location, world.player) for location in goal) >= count)
