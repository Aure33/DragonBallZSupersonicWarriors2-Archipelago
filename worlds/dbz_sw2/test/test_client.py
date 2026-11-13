import unittest

from .. import ram
from ..client import (apply_corrections, battle_lost, character_masks, course_ranks, cycle_open_cell, fighters_hp,
                      first_open_cell, pressed,
                      goal_reached,
                      level_corrections, map_flag_corrections, maximum_playable, maximum_target, maximum_won_level,
                      reachable_corrections, received_levels, won_locations)
from ..data import CHARACTER_BITS, GOKU, RANKS, STORIES
from ..items import ITEM_NAME_TO_ID, MAXIMUM_MODE, level_item
from ..options import Goal
from ..locations import LOCATION_NAME_TO_ID, level_location


def record(*states: int) -> bytes:
    """A Goku story record with these level states (the game fills the unused slots with 5)."""
    levels = list(states) + [ram.LEVEL_LOCKED] * (GOKU.levels - len(states)) + [ram.LEVEL_WON] * (20 - GOKU.levels)
    return bytes([0x80, 0xFF, 0, 0] + levels)


class TestClient(unittest.TestCase):
    def test_won_level_is_a_check(self) -> None:
        location = LOCATION_NAME_TO_ID[level_location(GOKU, 1)]
        self.assertEqual({location}, won_locations({"Goku": record(5, 3)}, set(LOCATION_NAME_TO_ID.values())))

    def test_learned_technique_is_a_check(self) -> None:
        kaioken = LOCATION_NAME_TO_ID["Goku Story - Learn Kaioken"]  # bit 0, seen set in game before the first fight
        learned = bytes([0x81]) + record(3)[1:]
        self.assertIn(kaioken, won_locations({"Goku": learned}, set(LOCATION_NAME_TO_ID.values())))
        self.assertNotIn(kaioken, won_locations({"Goku": record(3)}, set(LOCATION_NAME_TO_ID.values())))

    def test_unused_slots_are_not_checks(self) -> None:
        self.assertEqual(set(), won_locations({"Goku": record(3)}, set(LOCATION_NAME_TO_ID.values())))

    def test_level_opened_by_the_game_closes_again(self) -> None:
        self.assertEqual({2: ram.LEVEL_LOCKED}, level_corrections(record(5, 3), GOKU, set()))

    def test_received_level_opens(self) -> None:
        received = received_levels([ITEM_NAME_TO_ID[level_item(GOKU, 10)]])
        self.assertEqual({10: ram.LEVEL_OPEN}, level_corrections(record(3), GOKU, received))

    def test_won_level_is_left_alone(self) -> None:
        self.assertEqual({}, level_corrections(record(5, 5, 5), GOKU, {("Goku", 2), ("Goku", 3)}))

    def test_cursor_goes_to_the_first_open_level(self) -> None:
        state = list(record(5))
        state[4 + 9] = ram.LEVEL_OPEN  # level 10, cell 12 (seen in game)
        self.assertEqual(12, first_open_cell(bytes(state), GOKU))
        self.assertIsNone(first_open_cell(record(5, 5), GOKU))


class TestMapOnScreen(unittest.TestCase):
    # Flags of the Goku map seen in game with only level 1 open: links in the low bits, CELL_REACHABLE on cell 0.
    FLAGS = bytes([0x12, 0x02, 0, 0x0A, 0x06, 0x09, 0x0F, 0x0E, 0x0D, 0x07, 0, 0x03, 0x03, 0, 0x03, 0, 0x01, 0x01, 0,
                   0x01])

    def test_nothing_to_do_when_the_map_matches(self) -> None:
        self.assertEqual({}, map_flag_corrections(record(3), GOKU, self.FLAGS))

    def test_level_opened_by_the_game_on_screen_is_out_of_reach(self) -> None:
        flags = bytearray(self.FLAGS)
        flags[5] |= ram.CELL_REACHABLE  # level 2, opened by the game after the win of level 1
        self.assertEqual({5: 0x09}, map_flag_corrections(record(5), GOKU, bytes(flags)))

    def test_received_level_is_in_reach(self) -> None:
        corrected = apply_corrections(record(5), {10: ram.LEVEL_OPEN})
        self.assertEqual({12: 0x13}, map_flag_corrections(corrected, GOKU, self.FLAGS))


class TestCharacters(unittest.TestCase):
    FRIEZA_BIT = 1 << CHARACTER_BITS["Frieza"]
    BARDOCK_BIT = 1 << CHARACTER_BITS["Bardock"]

    def test_character_unlocked_by_the_game_is_locked_again(self) -> None:
        self.assertEqual((0, 0), character_masks(self.FRIEZA_BIT, self.FRIEZA_BIT, []))

    def test_received_character_is_unlocked_and_new(self) -> None:
        received = [ITEM_NAME_TO_ID["Frieza"]]
        self.assertEqual((self.FRIEZA_BIT, self.FRIEZA_BIT), character_masks(0, 0, received))
        self.assertEqual((self.FRIEZA_BIT, 0), character_masks(self.FRIEZA_BIT, 0, received))

    def test_every_character_is_an_item(self) -> None:
        self.assertEqual((0, 0), character_masks(self.BARDOCK_BIT, self.BARDOCK_BIT, []))
        self.assertEqual((self.BARDOCK_BIT, self.BARDOCK_BIT), character_masks(0, 0, [ITEM_NAME_TO_ID["Bardock"]]))


class TestGoal(unittest.TestCase):
    def test_goal(self) -> None:
        last_levels = {LOCATION_NAME_TO_ID[level_location(story, story.levels)] for story in STORIES}
        goku_last = LOCATION_NAME_TO_ID[level_location(GOKU, GOKU.levels)]
        mania_last = LOCATION_NAME_TO_ID["Maximum Mania - Level 20 Cleared"]
        self.assertTrue(goal_reached(Goal.option_all_stories, last_levels))
        self.assertFalse(goal_reached(Goal.option_all_stories, last_levels - {goku_last}))
        self.assertTrue(goal_reached(Goal.option_goku_story, {goku_last}))
        self.assertFalse(goal_reached(Goal.option_maximum_mania, last_levels))
        self.assertTrue(goal_reached(Goal.option_maximum_mania, {mania_last}))

    def test_stories_required(self) -> None:
        last_levels = [LOCATION_NAME_TO_ID[level_location(story, story.levels)] for story in STORIES]
        self.assertTrue(goal_reached(Goal.option_all_stories, set(last_levels[:3]), stories_required=3))
        self.assertFalse(goal_reached(Goal.option_all_stories, set(last_levels[:2]), stories_required=3))


class TestMaximum(unittest.TestCase):
    NOVICE, HARD = RANKS[0], RANKS[1]

    def ids(self, *names: str) -> list[int]:
        return [ITEM_NAME_TO_ID[name] for name in names]

    def test_levels_need_the_mode_and_the_rank(self) -> None:
        self.assertEqual(set(), maximum_playable(self.NOVICE, self.ids("Maximum Novice - Level 10")))
        received = self.ids(MAXIMUM_MODE, "Maximum Novice - Level 10", "Maximum Hard - Level 3")
        self.assertEqual({1, 10}, maximum_playable(self.NOVICE, received))
        self.assertEqual(set(), maximum_playable(self.HARD, received))
        self.assertEqual({1, 3}, maximum_playable(self.HARD, received + self.ids("Maximum Hard Rank")))

    def test_a_win_adds_one_to_the_progress_written(self) -> None:
        self.assertEqual(10, maximum_won_level(10, 9))  # seen in game: level 10 won with the progress at 9
        self.assertIsNone(maximum_won_level(9, 9))
        self.assertIsNone(maximum_won_level(10, None))
        self.assertIsNone(maximum_won_level(15, 9))

    def test_ranks_offered_on_the_rank_choice(self) -> None:
        self.assertEqual(bytes([0, 0]), course_ranks(self.ids(MAXIMUM_MODE)))
        self.assertEqual(bytes([0, 0xFF]), course_ranks(self.ids("Maximum Mania Rank")))

    def test_cursor_goes_to_the_first_level_not_won(self) -> None:
        level_1 = LOCATION_NAME_TO_ID["Maximum Novice - Level 1 Cleared"]
        self.assertEqual(7, maximum_target(self.NOVICE, {1, 10}, {level_1}))  # level 10: cell 7, seen in game
        self.assertIsNone(maximum_target(self.NOVICE, {1}, {level_1}))

    def test_reachable_cells(self) -> None:
        flags = bytes([0x12] + [0x0A] * 19)
        self.assertEqual({0: 0x02, 7: 0x1A}, reachable_corrections(self.NOVICE.cells, {10}, flags))


class TestDeathLink(unittest.TestCase):
    @staticmethod
    def slots(*fighters: tuple[int, int]) -> bytes:
        data = bytearray(ram.FIGHTER_SLOT_SIZE * (ram.FIGHTER_SLOTS - 1) + 4)
        for slot, (hp, top) in enumerate(fighters):
            data[slot * ram.FIGHTER_SLOT_SIZE:slot * ram.FIGHTER_SLOT_SIZE + 4] = (
                hp.to_bytes(2, "little") + top.to_bytes(2, "little"))
        return bytes(data)

    def test_empty_slots_are_left_out(self) -> None:
        self.assertEqual([5173, 13000], fighters_hp(self.slots((5173, 13000), (13000, 13000))))

    def test_loss_when_the_battle_ends_with_every_fighter_down(self) -> None:
        self.assertTrue(battle_lost(ram.FIGHT_ON, ram.FIGHT_OVER, [0, 0]))
        self.assertFalse(battle_lost(ram.FIGHT_ON, ram.FIGHT_OVER, [0, 900]))  # won
        self.assertFalse(battle_lost(ram.FIGHT_OVER, ram.FIGHT_OVER, [0, 0]))  # already counted
        self.assertFalse(battle_lost(ram.FIGHT_ON, ram.FIGHT_OVER, []))


class TestCycleCursor(unittest.TestCase):
    @staticmethod
    def record(open_levels: set[int], won: set[int] = frozenset()) -> bytes:
        data = bytearray(ram.STORY_RECORD_SIZE)
        for level in open_levels:
            data[ram.LEVEL_STATES_OFFSET + level - 1] = ram.LEVEL_OPEN
        for level in won:
            data[ram.LEVEL_STATES_OFFSET + level - 1] = ram.LEVEL_WON
        return bytes(data)

    def test_r_and_l_go_round_the_open_levels(self) -> None:
        record = self.record({1, 10, 12}, won={2})
        first, tenth, twelfth = GOKU.cells[0], GOKU.cells[9], GOKU.cells[11]
        self.assertEqual(tenth, cycle_open_cell(record, GOKU, first, 1))
        self.assertEqual(first, cycle_open_cell(record, GOKU, twelfth, 1))
        self.assertEqual(twelfth, cycle_open_cell(record, GOKU, first, -1))
        self.assertEqual(first, cycle_open_cell(record, GOKU, GOKU.cells[1], 1))  # cursor on a won level

    def test_nothing_open(self) -> None:
        self.assertIsNone(cycle_open_cell(self.record(set()), GOKU, 0, 1))

    def test_only_a_new_press_counts(self) -> None:
        self.assertTrue(pressed(0, ram.KEY_R, ram.KEY_R))
        self.assertFalse(pressed(ram.KEY_R, ram.KEY_R, ram.KEY_R))
