from __future__ import annotations

import logging
from collections.abc import Collection
from typing import TYPE_CHECKING

from NetUtils import ClientStatus
import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from . import ram
from .data import STORIES, Story
from .items import GAME_NAME, ITEM_NAME_TO_ID, LEVEL_ITEMS
from .locations import LEVEL_LOCATIONS, level_location_id
from .rom import PATCH_FILE_ENDING

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

logger = logging.getLogger("Client")

ITEM_NAMES = {ap_id: name for name, ap_id in ITEM_NAME_TO_ID.items()}
GOAL_STORY = STORIES[0]


def record_address(story: Story) -> int:
    return ram.STORY_RECORDS + story.record * ram.STORY_RECORD_SIZE


def level_state(record: bytes, level: int) -> int:
    """State of `level` (1-based) in a story record: ram.LEVEL_LOCKED, LEVEL_OPEN or LEVEL_WON (or another value)."""
    return record[ram.LEVEL_STATES_OFFSET + level - 1]


def received_levels(item_ids: Collection[int]) -> set[tuple[str, int]]:
    """(story name, level) of every level item among `item_ids`."""
    return {(LEVEL_ITEMS[ap_id][0].name, LEVEL_ITEMS[ap_id][1]) for ap_id in item_ids if ap_id in LEVEL_ITEMS}


def won_locations(records: dict[str, bytes], location_ids: Collection[int]) -> set[int]:
    """Locations among `location_ids` whose level is won in the story records (story name -> record)."""
    won = set()
    for location_id in location_ids:
        if location_id in LEVEL_LOCATIONS:
            story, level = LEVEL_LOCATIONS[location_id]
            if story.name in records and level_state(records[story.name], level) == ram.LEVEL_WON:
                won.add(location_id)
    return won


def level_corrections(record: bytes, story: Story, received: set[tuple[str, int]]) -> dict[int, int]:
    """Level -> state to write so that exactly the received levels (and level 1) are open.

    Winning a level makes the game open the next ones: they close again until their item arrives. A level that is won
    is never touched.
    """
    corrections = {}
    for level in range(1, story.levels + 1):
        wanted = level == 1 or (story.name, level) in received
        state = level_state(record, level)
        if wanted and state == ram.LEVEL_LOCKED:
            corrections[level] = ram.LEVEL_OPEN
        elif not wanted and state == ram.LEVEL_OPEN:
            corrections[level] = ram.LEVEL_LOCKED
    return corrections


def first_open_cell(record: bytes, story: Story) -> int | None:
    """Map cell of the first open level not won yet, where the cursor goes when the map is shown."""
    for level in range(1, story.levels + 1):
        if level_state(record, level) == ram.LEVEL_OPEN:
            return story.cells[level - 1]
    return None


class DbzSw2Client(BizHawkClient):
    game = GAME_NAME
    system = "NDS"
    patch_suffix = PATCH_FILE_ENDING

    def __init__(self) -> None:
        super().__init__()
        self.cursor_pending = False
        """The story map just showed: the cursor goes to the first open level once the game has set it up."""
        self.was_on_story_map = False
        self.announced: int | None = None

    async def validate_rom(self, ctx: BizHawkClientContext) -> bool:
        try:
            header = (await bizhawk.read(
                ctx.bizhawk_ctx, [(ram.ROM_HEADER_COPY, len(ram.EXPECTED_HEADER), ram.MAIN_RAM)]
            ))[0]
        except bizhawk.RequestFailedError:
            return False
        if header != ram.EXPECTED_HEADER:
            return False
        ctx.game = self.game
        ctx.items_handling = 0b111  # every item comes from the server, own world included
        ctx.watcher_timeout = 0.5
        return True

    async def game_watcher(self, ctx: BizHawkClientContext) -> None:
        if ctx.server is None or ctx.server.socket.closed or ctx.slot is None:
            return
        try:
            reads = [(ram.SAVE_IMAGE, len(ram.SAVE_MAGIC), ram.MAIN_RAM), (ram.SCREEN, 1, ram.MAIN_RAM),
                     (ram.MAP_KIND, 1, ram.MAIN_RAM), (ram.SHOWN_STORY, 1, ram.MAIN_RAM)]
            reads += [(record_address(story), ram.STORY_RECORD_SIZE, ram.MAIN_RAM) for story in STORIES]
            magic, screen, map_kind, shown_story, *record_list = await bizhawk.read(ctx.bizhawk_ctx, reads)
            if magic != ram.SAVE_MAGIC:
                return  # no save loaded yet
            records = {story.name: record for story, record in zip(STORIES, record_list)}

            won = won_locations(records, ctx.server_locations)
            new_checks = won - ctx.locations_checked
            if new_checks:
                ctx.locations_checked |= new_checks
                await ctx.check_locations(new_checks)
            goal = level_location_id(GOAL_STORY, GOAL_STORY.levels)
            if not ctx.finished_game and goal in won:
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                ctx.finished_game = True

            received = received_levels([item.item for item in ctx.items_received])
            for story in STORIES:
                await self.open_received_levels(ctx, story, records[story.name], received)

            on_story_map = screen[0] == ram.SCREEN_MAP and map_kind[0] == ram.STORY_MAP_KIND
            if on_story_map and not self.was_on_story_map:
                self.cursor_pending = True
            if not on_story_map:
                self.cursor_pending = False
            if self.cursor_pending and shown_story[0] < len(STORIES):
                self.cursor_pending = not await self.place_cursor(ctx, STORIES[shown_story[0]])
            self.was_on_story_map = on_story_map
            await self.announce_items(ctx)
        except bizhawk.RequestFailedError:
            pass

    async def open_received_levels(
        self, ctx: BizHawkClientContext, story: Story, record: bytes, received: set[tuple[str, int]]
    ) -> None:
        corrections = level_corrections(record, story, received)
        if corrections:
            address = record_address(story) + ram.LEVEL_STATES_OFFSET
            await bizhawk.guarded_write(
                ctx.bizhawk_ctx,
                [(address + level - 1, [state], ram.MAIN_RAM) for level, state in corrections.items()],
                [(record_address(story), record, ram.MAIN_RAM)],
            )

    async def place_cursor(self, ctx: BizHawkClientContext, story: Story) -> bool:
        """A level opened by an item may not be linked to the won ones: put the cursor on it when the map shows.

        The game sets the cursor up after the map appears: write until it stays. True once done (or nothing to do).
        """
        record, cursor = await bizhawk.read(ctx.bizhawk_ctx, [
            (record_address(story), ram.STORY_RECORD_SIZE, ram.MAIN_RAM), (ram.STORY_CURSOR, 1, ram.MAIN_RAM)])
        cell = first_open_cell(record, story)
        if cell is None or cursor[0] == cell:
            return True
        await bizhawk.guarded_write(
            ctx.bizhawk_ctx, [(ram.STORY_CURSOR, [cell], ram.MAIN_RAM)],
            [(ram.SCREEN, [ram.SCREEN_MAP], ram.MAIN_RAM), (ram.MAP_KIND, [ram.STORY_MAP_KIND], ram.MAIN_RAM)],
        )
        return False

    async def announce_items(self, ctx: BizHawkClientContext) -> None:
        if self.announced is None:
            self.announced = len(ctx.items_received)  # items received before this session were already shown
        for item in ctx.items_received[self.announced:]:
            await bizhawk.display_message(ctx.bizhawk_ctx, f"Received {ITEM_NAMES.get(item.item, item.item)}")
        self.announced = len(ctx.items_received)
