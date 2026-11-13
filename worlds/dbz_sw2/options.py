from dataclasses import dataclass

from Options import Choice, DeathLink, DefaultOnToggle, PerGameCommonOptions, Range


class Goal(Choice):
    """
    all_stories: win the last level (the level with the highest number on its map) of as many stories as
    stories_required asks for.
    goku_story: win the last level of Goku's story; a shorter game.
    maximum_mania: win the last level (20) of Maximum mode's Mania rank.
    """

    display_name = "Goal"
    option_all_stories = 0
    option_goku_story = 1
    option_maximum_mania = 2
    default = 0


class StoriesRequired(Range):
    """
    With goal all_stories: how many stories must be finished (any of them). 15 = every story.
    """

    display_name = "Stories Required"
    range_start = 1
    range_end = 15
    default = 15


class MaximumMode(DefaultOnToggle):
    """
    Include Maximum mode: its 60 levels are locations, and the mode, its ranks and its levels are items.
    Off: Maximum mode is left as in the original game. Always on with goal maximum_mania.
    """

    display_name = "Maximum Mode"


@dataclass
class DbzSw2Options(PerGameCommonOptions):
    goal: Goal
    stories_required: StoriesRequired
    maximum_mode: MaximumMode
    death_link: DeathLink
