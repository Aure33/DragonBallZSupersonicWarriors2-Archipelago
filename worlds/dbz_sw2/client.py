from __future__ import annotations

import logging
from collections.abc import Collection
from typing import TYPE_CHECKING

from NetUtils import ClientStatus
import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from . import ram
from .data import CHARACTER_BITS, STORIES, STORY_CHARACTERS, Story
from .items import CHARACTER_ITEMS, GAME_NAME, ITEM_NAME_TO_ID, LEVEL_ITEMS
from .locations import LEVEL_LOCATIONS, TECHNIQUE_LOCATIONS, goal_stories
from .rom import PATCH_FILE_ENDING

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

logger = logging.getLogger("Client")

ITEM_NAMES = {ap_id: name for name, ap_id in ITEM_NAME_TO_ID.items()}
ITEM_CHARACTERS = sum(1 << CHARACTER_BITS[character] for character in STORY_CHARACTERS)
"""Character bits that come from items; the game keeps unlocking the other characters itself."""


def record_address(story: Story) -> int:
    return ram.STORY_RECORDS + story.record * ram.STORY_RECORD_SIZE


def level_state(record: bytes, level: int) -> int:
    """State of `level` (1-based) in a story record: ram.LEVEL_LOCKED, LEVEL_OPEN or LEVEL_WON (or another value)."""
    return record[ram.LEVEL_STATES_OFFSET + level - 1]


def received_levels(item_ids: Collection[int]) -> set[tuple[str, int]]:
    """(story name, level) of every level item among `item_ids`."""
    return {(LEVEL_ITEMS[ap_id][0].name, LEVEL_ITEMS[ap_id][1]) for ap_id in item_ids if ap_id in LEVEL_ITEMS}


def won_locations(records: dict[str, bytes], location_ids: Collection[int]) -> set[int]:
    """Locations among `location_ids` done in the story records (story name -> record): levels won, techniques
    learned."""
    won = set()
    for location_id in location_ids:
        if location_id in LEVEL_LOCATIONS:
            story, level = LEVEL_LOCATIONS[location_id]
            if story.name in records and level_state(records[story.name], level) == ram.LEVEL_WON:
                won.add(location_id)
        elif location_id in TECHNIQUE_LOCATIONS:
            technique = TECHNIQUE_LOCATIONS[location_id]
            record = records.get(technique.story.name)
            if record is not None and int.from_bytes(record[:ram.TECHNIQUES_SIZE], "little") >> technique.bit & 1:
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


def character_masks(unlocked: int, new: int, item_ids: Collection[int]) -> tuple[int, int]:
    """Character masks (unlocked, "new" marks) to have: the item characters are unlocked when received, and only then.

    A character received is marked new, like when the game unlocks it.
    """
    wanted = sum(1 << CHARACTER_BITS[CHARACTER_ITEMS[ap_id]] for ap_id in set(item_ids) if ap_id in CHARACTER_ITEMS)
    added = wanted & ~unlocked
    removed = ITEM_CHARACTERS & ~wanted
    return (unlocked & ~ITEM_CHARACTERS) | wanted, (new & ~removed) | added


def goal_reached(records: dict[str, bytes], goal: int) -> bool:
    return all(level_state(records[story.name], story.levels) == ram.LEVEL_WON for story in goal_stories(goal))


def apply_corrections(record: bytes, corrections: dict[int, int]) -> bytes:
    """The record once the level states in `corrections` (level -> state) are written."""
    states = bytearray(record)
    for level, state in corrections.items():
        states[ram.LEVEL_STATES_OFFSET + level - 1] = state
    return bytes(states)


def map_flag_corrections(record: bytes, story: Story, flags: bytes) -> dict[int, int]:
    """Cell -> flag byte so that the cursor of the map on screen reaches the playable levels, and only them.

    `flags` holds the flag byte of each cell of the map. After a win, the map on screen lets the cursor reach the
    levels the game opened, even once the client has closed them again in the record.
    """
    corrections = {}
    for level, cell in enumerate(story.cells, start=1):
        if level_state(record, level) in ram.PLAYABLE_STATES:
            wanted = flags[cell] | ram.CELL_REACHABLE
        else:
            wanted = flags[cell] & ~ram.CELL_REACHABLE
        if wanted != flags[cell]:
            corrections[cell] = wanted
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
            reads = [(ram.SAVE_IMAGE, len(ram.SAVE_MAGIC), ram.MAIN_RAM), (ram.STORY_MAP_SHOWN, 1, ram.MAIN_RAM),
                     (ram.MAP_CELLS, 4, ram.MAIN_RAM), (ram.SHOWN_STORY, 1, ram.MAIN_RAM),
                     (ram.CHARACTERS, 8, ram.MAIN_RAM)]
            reads += [(record_address(story), ram.STORY_RECORD_SIZE, ram.MAIN_RAM) for story in STORIES]
            magic, map_shown, cells, shown_story, characters, *record_list = await bizhawk.read(
                ctx.bizhawk_ctx, reads)
            if magic != ram.SAVE_MAGIC:
                return  # no save loaded yet
            records = {story.name: record for story, record in zip(STORIES, record_list)}

            won = won_locations(records, ctx.server_locations)
            new_checks = won - ctx.locations_checked
            if new_checks:
                ctx.locations_checked |= new_checks
                await ctx.check_locations(new_checks)
            if not ctx.finished_game and ctx.slot_data is not None and goal_reached(records, ctx.slot_data["goal"]):
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                ctx.finished_game = True

            item_ids = [item.item for item in ctx.items_received]
            received = received_levels(item_ids)
            for story in STORIES:
                corrections = level_corrections(records[story.name], story, received)
                if corrections:
                    await self.correct_levels(ctx, story, records[story.name], corrections)
                    records[story.name] = apply_corrections(records[story.name], corrections)
            await self.unlock_received_characters(ctx, characters, item_ids)

            cells_address = int.from_bytes(cells, "little") - ram.DS_MAIN_RAM_START
            on_story_map = (map_shown[0] == ram.STORY_MAP_SHOWN_VALUE and shown_story[0] < len(STORIES)
                            and 0 < cells_address < ram.DS_MAIN_RAM_SIZE)
            if on_story_map and not self.was_on_story_map:
                self.cursor_pending = True
            if not on_story_map:
                self.cursor_pending = False
            if on_story_map:
                story = STORIES[shown_story[0]]
                guard = [(ram.STORY_MAP_SHOWN, map_shown, ram.MAIN_RAM), (ram.MAP_CELLS, cells, ram.MAIN_RAM),
                         (ram.SHOWN_STORY, shown_story, ram.MAIN_RAM)]
                await self.correct_map(ctx, story, records[story.name], cells_address, guard)
                if self.cursor_pending:
                    self.cursor_pending = not await self.place_cursor(ctx, story, records[story.name], guard)
            self.was_on_story_map = on_story_map
            await self.announce_items(ctx)
        except bizhawk.RequestFailedError:
            pass

    async def correct_levels(
        self, ctx: BizHawkClientContext, story: Story, record: bytes, corrections: dict[int, int]
    ) -> None:
        address = record_address(story) + ram.LEVEL_STATES_OFFSET
        await bizhawk.guarded_write(
            ctx.bizhawk_ctx,
            [(address + level - 1, [state], ram.MAIN_RAM) for level, state in corrections.items()],
            [(record_address(story), record, ram.MAIN_RAM)],
        )

    async def correct_map(
        self, ctx: BizHawkClientContext, story: Story, record: bytes, cells_address: int,
        guard: list[tuple[int, bytes, str]]
    ) -> None:
        """Let the cursor of the map on screen reach the open and won levels, and only them."""
        table = (await bizhawk.read(
            ctx.bizhawk_ctx, [(cells_address, ram.MAP_CELL_COUNT * ram.MAP_CELL_SIZE, ram.MAIN_RAM)]))[0]
        flags = table[ram.MAP_CELL_FLAGS_OFFSET::ram.MAP_CELL_SIZE]
        corrections = map_flag_corrections(record, story, flags)
        if corrections:
            flag_address = cells_address + ram.MAP_CELL_FLAGS_OFFSET
            await bizhawk.guarded_write(
                ctx.bizhawk_ctx,
                [(flag_address + cell * ram.MAP_CELL_SIZE, [flag], ram.MAIN_RAM) for cell, flag in corrections.items()],
                guard + [(cells_address, table, ram.MAIN_RAM)],
            )

    async def unlock_received_characters(
        self, ctx: BizHawkClientContext, characters: bytes, item_ids: Collection[int]
    ) -> None:
        unlocked, new = int.from_bytes(characters[:4], "little"), int.from_bytes(characters[4:], "little")
        masks = character_masks(unlocked, new, item_ids)
        if masks != (unlocked, new):
            await bizhawk.guarded_write(
                ctx.bizhawk_ctx,
                [(ram.CHARACTERS, b"".join(mask.to_bytes(4, "little") for mask in masks), ram.MAIN_RAM)],
                [(ram.CHARACTERS, characters, ram.MAIN_RAM)],
            )

    async def place_cursor(
        self, ctx: BizHawkClientContext, story: Story, record: bytes, guard: list[tuple[int, bytes, str]]
    ) -> bool:
        """A level opened by an item may not be linked to the won ones: put the cursor on it when the map shows.

        Write until the cursor stays there. True once done (or nothing to do).
        """
        cursor = (await bizhawk.read(ctx.bizhawk_ctx, [(ram.STORY_CURSOR, 1, ram.MAIN_RAM)]))[0]
        cell = first_open_cell(record, story)
        if cell is None or cursor[0] == cell:
            return True
        await bizhawk.guarded_write(ctx.bizhawk_ctx, [(ram.STORY_CURSOR, [cell], ram.MAIN_RAM)], guard)
        return False

    async def announce_items(self, ctx: BizHawkClientContext) -> None:
        if self.announced is None:
            self.announced = len(ctx.items_received)  # items received before this session were already shown
        for item in ctx.items_received[self.announced:]:
            await bizhawk.display_message(ctx.bizhawk_ctx, f"Received {ITEM_NAMES.get(item.item, item.item)}")
        self.announced = len(ctx.items_received)
