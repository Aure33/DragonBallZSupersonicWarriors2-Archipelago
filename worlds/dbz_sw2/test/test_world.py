from BaseClasses import CollectionState

from ..data import CHARACTER_BITS, GOKU, STORIES, STORY_CHARACTERS, STORY_TECHNIQUES
from ..items import level_item
from ..locations import level_location, technique_location
from . import DbzSw2TestBase

FRIEZA = next(story for story in STORIES if story.name == "Frieza")
CELL = next(story for story in STORIES if story.name == "Cell")


class TestData(DbzSw2TestBase):
    def test_155_levels_on_20_cell_maps(self) -> None:
        self.assertEqual(155, sum(story.levels for story in STORIES))
        for story in STORIES:
            self.assertEqual(len(story.cells), len(set(story.cells)), story.name)
            self.assertTrue(all(0 <= cell < 20 for cell in story.cells), story.name)

    def test_techniques_are_learned_on_a_level_of_their_story(self) -> None:
        self.assertEqual(72, len(STORY_TECHNIQUES))
        for technique in STORY_TECHNIQUES:
            self.assertTrue(1 <= technique.level <= technique.story.levels, technique)

    def test_story_characters_are_known(self) -> None:
        self.assertTrue(set(STORY_CHARACTERS) <= set(CHARACTER_BITS))
        self.assertEqual(7, sum(1 for story in STORIES if not story.characters))


class TestStories(DbzSw2TestBase):
    def test_level_1_is_open_from_the_start(self) -> None:
        self.assertTrue(self.can_reach_location(level_location(GOKU, 1)))

    def test_a_level_needs_its_item(self) -> None:
        self.assertFalse(self.can_reach_location(level_location(GOKU, 10)))
        self.collect_by_name(level_item(GOKU, 10))
        self.assertTrue(self.can_reach_location(level_location(GOKU, 10)))

    def test_a_technique_needs_its_level(self) -> None:
        relax = next(technique for technique in STORY_TECHNIQUES if technique.name == "Relax!")  # Frieza, level 9
        self.collect_by_name("Frieza")
        self.assertFalse(self.can_reach_location(technique_location(relax)))
        self.collect_by_name(level_item(FRIEZA, 9))
        self.assertTrue(self.can_reach_location(technique_location(relax)))

    def test_a_hidden_story_needs_its_character(self) -> None:
        self.assertFalse(self.can_reach_location(level_location(FRIEZA, 1)))
        self.collect_by_name(level_item(FRIEZA, 2))
        self.assertFalse(self.can_reach_location(level_location(FRIEZA, 2)))
        self.collect_by_name("Frieza")
        self.assertTrue(self.can_reach_location(level_location(FRIEZA, 1)))
        self.assertTrue(self.can_reach_location(level_location(FRIEZA, 2)))

    def test_either_cell_opens_his_story(self) -> None:
        location = self.multiworld.get_location(level_location(CELL, 1), self.player)
        self.assertFalse(location.can_reach(CollectionState(self.multiworld)))
        for character in CELL.characters:
            with self.subTest(character):
                state = CollectionState(self.multiworld)
                state.collect(self.get_item_by_name(character))
                self.assertTrue(location.can_reach(state))

    def test_goal_needs_the_last_level_of_every_story(self) -> None:
        for story in (GOKU, FRIEZA):
            with self.subTest(story.name):
                state = CollectionState(self.multiworld)
                self.collect_all_but(level_item(story, story.levels), state)
                self.assertFalse(self.multiworld.can_beat_game(state))
                state.collect(self.get_item_by_name(level_item(story, story.levels)))
                self.assertTrue(self.multiworld.can_beat_game(state))


class TestMaximum(DbzSw2TestBase):
    def test_a_maximum_level_needs_the_mode_its_rank_and_its_item(self) -> None:
        self.assertFalse(self.can_reach_location("Maximum Hard - Level 1 Cleared"))
        self.collect_by_name("Maximum Hard Rank")
        self.assertFalse(self.can_reach_location("Maximum Hard - Level 1 Cleared"))
        self.collect_by_name("Maximum Mode")
        self.assertTrue(self.can_reach_location("Maximum Hard - Level 1 Cleared"))
        self.assertFalse(self.can_reach_location("Maximum Hard - Level 10 Cleared"))
        self.collect_by_name("Maximum Hard - Level 10")
        self.assertTrue(self.can_reach_location("Maximum Hard - Level 10 Cleared"))


class TestManiaGoal(DbzSw2TestBase):
    options = {"goal": "maximum_mania"}

    def test_goal_is_the_last_mania_level(self) -> None:
        self.collect_all_but("Maximum Mania - Level 20")
        self.assertBeatable(False)
        self.collect_by_name("Maximum Mania - Level 20")
        self.assertBeatable(True)


class TestGokuGoal(DbzSw2TestBase):
    options = {"goal": "goku_story"}

    def test_goal_needs_only_goku(self) -> None:
        self.collect_all_but([level_item(FRIEZA, FRIEZA.levels), level_item(GOKU, GOKU.levels)])
        self.assertBeatable(False)
        self.collect_by_name(level_item(GOKU, GOKU.levels))
        self.assertBeatable(True)


class TestThreeStories(DbzSw2TestBase):
    options = {"stories_required": 3}

    def test_any_three_stories_win(self) -> None:
        state = CollectionState(self.multiworld)
        for story in STORIES[:3]:
            for level in range(2, story.levels + 1):
                state.collect(self.get_item_by_name(level_item(story, level)))
        self.assertTrue(self.multiworld.can_beat_game(state))
        self.assertEqual(3, self.world.fill_slot_data()["stories_required"])


class TestWithoutMaximum(DbzSw2TestBase):
    options = {"maximum_mode": False}

    def test_no_maximum_location_nor_item(self) -> None:
        names = [location.name for location in self.multiworld.get_locations(self.player)]
        self.assertFalse([name for name in names if name.startswith("Maximum")])
        pool = [item.name for item in self.multiworld.itempool if item.player == self.player]
        self.assertFalse([name for name in pool if name.startswith("Maximum")])
        self.assertEqual(0, self.world.fill_slot_data()["maximum_mode"])


class TestManiaGoalForcesMaximum(DbzSw2TestBase):
    options = {"goal": "maximum_mania", "maximum_mode": False}

    def test_maximum_is_included(self) -> None:
        self.assertTrue(self.multiworld.get_location("Maximum Mania - Level 20 Cleared", self.player))
