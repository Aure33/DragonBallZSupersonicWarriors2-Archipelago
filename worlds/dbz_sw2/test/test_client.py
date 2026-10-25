import unittest

from .. import ram
from ..client import first_open_cell, level_corrections, received_levels, won_locations
from ..data import GOKU
from ..items import ITEM_NAME_TO_ID, level_item
from ..locations import LOCATION_NAME_TO_ID, level_location


def record(*states: int) -> bytes:
    """A Goku story record with these level states (the game fills the unused slots with 5)."""
    levels = list(states) + [ram.LEVEL_LOCKED] * (GOKU.levels - len(states)) + [ram.LEVEL_WON] * (20 - GOKU.levels)
    return bytes([0x80, 0xFF, 0, 0] + levels)


class TestClient(unittest.TestCase):
    def test_won_level_is_a_check(self) -> None:
        location = LOCATION_NAME_TO_ID[level_location(GOKU, 1)]
        self.assertEqual({location}, won_locations({"Goku": record(5, 3)}, set(LOCATION_NAME_TO_ID.values())))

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
