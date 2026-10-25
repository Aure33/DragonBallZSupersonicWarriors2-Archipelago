from ..data import GOKU
from ..items import level_item
from ..locations import level_location
from . import DbzSw2TestBase


class TestGokuStory(DbzSw2TestBase):
    def test_level_1_is_open_from_the_start(self) -> None:
        self.assertTrue(self.can_reach_location(level_location(GOKU, 1)))

    def test_a_level_needs_its_item(self) -> None:
        self.assertFalse(self.can_reach_location(level_location(GOKU, 10)))
        self.collect_by_name(level_item(GOKU, 10))
        self.assertTrue(self.can_reach_location(level_location(GOKU, 10)))

    def test_goal_needs_the_last_level(self) -> None:
        self.collect_all_but(level_item(GOKU, GOKU.levels))
        self.assertBeatable(False)
        self.collect_by_name(level_item(GOKU, GOKU.levels))
        self.assertBeatable(True)
