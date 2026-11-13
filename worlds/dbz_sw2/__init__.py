import os
from typing import Any, ClassVar

from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld, World

from . import client as client  # importing the module registers the BizHawk client
from . import items, locations
from .options import DbzSw2Options, Goal
from .rom import DbzSw2ProcedurePatch, DbzSw2Settings


class DbzSw2WebWorld(WebWorld):
    game = items.GAME_NAME
    theme = "grass"
    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Dragon Ball Z - Supersonic Warriors 2 for Archipelago.",
            "English",
            "setup_en.md",
            "setup/en",
            ["Aure33"],
        ),
        Tutorial(
            "Multiworld Setup Guide",
            "Un guide pour jouer à Dragon Ball Z - Supersonic Warriors 2 avec Archipelago.",
            "Français",
            "setup_fr.md",
            "setup/fr",
            ["Aure33"],
        ),
    ]


class DbzSw2World(World):
    """
    Dragon Ball Z: Supersonic Warriors 2 is a 2D fighting game for the Nintendo DS. Each character's story is a map of
    battles; in this world, the levels of the maps open with items found in the multiworld.
    """

    game = items.GAME_NAME
    web = DbzSw2WebWorld()
    options_dataclass = DbzSw2Options
    options: DbzSw2Options
    settings_key = "dbz_sw2_settings"
    settings: ClassVar[DbzSw2Settings]

    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID

    def generate_early(self) -> None:
        if self.options.goal == Goal.option_maximum_mania:
            self.options.maximum_mode.value = 1

    def create_regions(self) -> None:
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        locations.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    def create_item(self, name: str) -> items.DbzSw2Item:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.FILLER_ITEM

    def fill_slot_data(self) -> dict[str, Any]:
        return {"goal": self.options.goal.value, "stories_required": self.options.stories_required.value,
                "maximum_mode": self.options.maximum_mode.value, "death_link": self.options.death_link.value}

    def generate_output(self, output_directory: str) -> None:
        # The patch holds no change to the game: opening it lets the BizHawk Client start BizHawk with the ROM.
        patch = DbzSw2ProcedurePatch(player=self.player, player_name=self.player_name)
        patch.write(os.path.join(output_directory,
                                 f"{self.multiworld.get_out_file_name_base(self.player)}{patch.patch_file_ending}"))
