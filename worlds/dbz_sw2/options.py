from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions


class Goal(Choice):
    """
    all_stories: win the last level of every story (the level with the highest number on its map).
    goku_story: win the last level of Goku's story; a shorter game.
    maximum_mania: win the last level (20) of Maximum mode's Mania rank.
    """

    display_name = "Goal"
    option_all_stories = 0
    option_goku_story = 1
    option_maximum_mania = 2
    default = 0


@dataclass
class DbzSw2Options(PerGameCommonOptions):
    goal: Goal
