from __future__ import annotations

import logging
from collections.abc import Collection
from typing import TYPE_CHECKING

from NetUtils import ClientStatus
import worlds._bizhawk as bizhawk
from worlds._bizhawk.client import BizHawkClient

from . import ram
from .data import CHARACTER_BITS, RANKS, STORIES, Rank, Story
from .items import (CHARACTER_ITEMS, GAME_NAME, ITEM_NAME_TO_ID, LEVEL_ITEMS, MAXIMUM_LEVEL_ITEMS, MAXIMUM_MODE,
                    rank_item)
from .locations import (LEVEL_LOCATIONS, LOCATION_NAME_TO_ID, TECHNIQUE_LOCATIONS, goal_count, goal_locations,
                        maximum_level_location_id)
from .options import Goal
from .rom import PATCH_FILE_ENDING

if TYPE_CHECKING:
    from worlds._bizhawk.context import BizHawkClientContext

logger = logging.getLogger("Client")

ITEM_NAMES = {ap_id: name for name, ap_id in ITEM_NAME_TO_ID.items()}
ITEM_CHARACTERS = sum(1 << bit for bit in CHARACTER_BITS.values())
"""Character bits that come from items: all of them."""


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


def fighters_hp(slots: bytes) -> list[int]:
    """HP of the player's fighters present in the battle (slots with a plausible max HP)."""
    hp = []
    for slot in range(ram.FIGHTER_SLOTS):
        current, top = int.from_bytes(slots[slot * ram.FIGHTER_SLOT_SIZE:][:2], "little"), \
            int.from_bytes(slots[slot * ram.FIGHTER_SLOT_SIZE + 2:][:2], "little")
        if 0 < top <= 60000 and current <= top:
            hp.append(current)
    return hp


def battle_lost(previous_phase: int | None, phase: int, hp: list[int]) -> bool:
    """The battle just ended (FIGHT_ON -> FIGHT_OVER) with every fighter of the player knocked out."""
    return previous_phase == ram.FIGHT_ON and phase == ram.FIGHT_OVER and bool(hp) and not any(hp)


def goal_reached(goal: int, checked: Collection[int], stories_required: int = 15) -> bool:
    done = sum(LOCATION_NAME_TO_ID[location] in checked for location in goal_locations(goal))
    return done >= goal_count(goal, stories_required)


def apply_corrections(record: bytes, corrections: dict[int, int]) -> bytes:
    """The record once the level states in `corrections` (level -> state) are written."""
    states = bytearray(record)
    for level, state in corrections.items():
        states[ram.LEVEL_STATES_OFFSET + level - 1] = state
    return bytes(states)


def reachable_corrections(cells: tuple[int, ...], playable: Collection[int], flags: bytes) -> dict[int, int]:
    """Cell -> flag byte so that the cursor of the map on screen reaches the playable levels, and only them.

    `cells` holds the cell of each level, `flags` the flag byte of each cell of the map.
    """
    corrections = {}
    for level, cell in enumerate(cells, start=1):
        if level in playable:
            wanted = flags[cell] | ram.CELL_REACHABLE
        else:
            wanted = flags[cell] & ~ram.CELL_REACHABLE
        if wanted != flags[cell]:
            corrections[cell] = wanted
    return corrections


def map_flag_corrections(record: bytes, story: Story, flags: bytes) -> dict[int, int]:
    """Flag corrections for a story map. After a win, the map on screen lets the cursor reach the levels the game
    opened, even once the client has closed them again in the record."""
    playable = {level for level in range(1, story.levels + 1) if level_state(record, level) in ram.PLAYABLE_STATES}
    return reachable_corrections(story.cells, playable, flags)


def maximum_playable(rank: Rank, item_ids: Collection[int]) -> set[int]:
    """Levels of the rank that can be played: level 1 once the rank can be chosen, the others when received."""
    names = {ITEM_NAMES[ap_id] for ap_id in item_ids if ap_id in ITEM_NAMES}
    if not {MAXIMUM_MODE, rank_item(rank)} <= names:
        return set()
    received = [MAXIMUM_LEVEL_ITEMS[ap_id] for ap_id in item_ids if ap_id in MAXIMUM_LEVEL_ITEMS]
    return {1} | {level for item_rank, level in received if item_rank == rank}


def maximum_won_level(progress: int, written: int | None) -> int | None:
    """Level won since the client wrote the rank's progress: the game adds one when the frontier level is won."""
    if written is not None and progress == written + 1:
        return progress
    return None


def course_ranks(item_ids: Collection[int]) -> bytes:
    """Bytes for Hard and Mania on the rank choice: chosen when their item is received."""
    names = {ITEM_NAMES[ap_id] for ap_id in item_ids if ap_id in ITEM_NAMES}
    return bytes(ram.RANK_AVAILABLE if rank_item(rank) in names else 0 for rank in RANKS[1:])


def maximum_target(rank: Rank, playable: Collection[int], checked: Collection[int]) -> int | None:
    """Cell of the first playable level of the rank not won yet, where the cursor goes when the map shows."""
    for level in sorted(playable):
        if maximum_level_location_id(rank, level) not in checked:
            return rank.cells[level - 1]
    return None


def first_open_cell(record: bytes, story: Story) -> int | None:
    """Map cell of the first open level not won yet, where the cursor goes when the map is shown."""
    for level in range(1, story.levels + 1):
        if level_state(record, level) == ram.LEVEL_OPEN:
            return story.cells[level - 1]
    return None


def cycle_open_cell(record: bytes, story: Story, cursor: int, step: int) -> int | None:
    """Cell of the next (step 1) or previous (step -1) open level not won yet after the cursor, going round."""
    cells = [story.cells[level - 1] for level in range(1, story.levels + 1)
             if level_state(record, level) == ram.LEVEL_OPEN]
    if not cells:
        return None
    if cursor in cells:
        return cells[(cells.index(cursor) + step) % len(cells)]
    return cells[0] if step > 0 else cells[-1]


def pressed(previous: int, held: int, key: int) -> bool:
    return bool(held & key) and not previous & key


class DbzSw2Client(BizHawkClient):
    game = GAME_NAME
    system = "NDS"
    patch_suffix = PATCH_FILE_ENDING

    def __init__(self) -> None:
        super().__init__()
        self.cursor_pending = False
        """The story map just showed: the cursor goes to the first open level once the game has set it up."""
        self.was_on_story_map = False
        self.maximum_cursor_pending = False
        self.was_on_maximum_map = False
        self.written_progress: list[int | None] = [None] * len(RANKS)
        """Progress of each rank last written by the client: one more means its frontier level was won."""
        self.announced: int | None = None
        self.previous_keys = 0
        self.previous_phase: int | None = None
        self.previous_death_link = 0.0
        self.death_pending = False
        self.ignore_next_defeat = False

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
                     (ram.CHARACTERS, 8, ram.MAIN_RAM), (ram.HELD_KEYS, 2, ram.MAIN_RAM)]
            reads += [(record_address(story), ram.STORY_RECORD_SIZE, ram.MAIN_RAM) for story in STORIES]
            magic, map_shown, cells, shown_story, characters, keys, *record_list = await bizhawk.read(
                ctx.bizhawk_ctx, reads)
            if magic != ram.SAVE_MAGIC:
                return  # no save loaded yet
            records = {story.name: record for story, record in zip(STORIES, record_list)}

            won = won_locations(records, ctx.server_locations)
            new_checks = won - ctx.locations_checked
            if new_checks:
                ctx.locations_checked |= new_checks
                await ctx.check_locations(new_checks)
            item_ids = [item.item for item in ctx.items_received]
            if (ctx.slot_data or {}).get("maximum_mode", 1):  # off: Maximum mode is left to the game
                await self.maximum_mode(ctx, item_ids)
            if (not ctx.finished_game and ctx.slot_data is not None
                    and goal_reached(ctx.slot_data["goal"], ctx.locations_checked,
                                     ctx.slot_data.get("stories_required", 15))):
                await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
                ctx.finished_game = True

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
                else:
                    await self.cycle_cursor(ctx, story, records[story.name], int.from_bytes(keys, "little"), guard)
            self.previous_keys = int.from_bytes(keys, "little")
            # A tap on L / R lasts about 0.1 s: look more often while a story map is on screen.
            ctx.watcher_timeout = 0.05 if on_story_map else 0.5
            self.was_on_story_map = on_story_map
            await self.announce_items(ctx)
            await self.death_link(ctx)
        except bizhawk.RequestFailedError:
            pass

    async def maximum_mode(self, ctx: BizHawkClientContext, item_ids: list[int]) -> None:
        """Maximum mode: open it with its item, let the rank choice offer the ranks received, let the cursor reach the
        levels received, and check a level when its win adds one to the progress the client wrote."""
        unlocks, progress, map_shown, rank_index, cursor, cells, course_shown = await bizhawk.read(ctx.bizhawk_ctx, [
            (ram.MODE_UNLOCKS, 1, ram.MAIN_RAM), (ram.MAXIMUM_PROGRESS, len(RANKS), ram.MAIN_RAM),
            (ram.MAXIMUM_MAP_SHOWN, 1, ram.MAIN_RAM), (ram.MAXIMUM_RANK, 1, ram.MAIN_RAM),
            (ram.MAXIMUM_CURSOR, 1, ram.MAIN_RAM), (ram.MAXIMUM_CELLS, 4, ram.MAIN_RAM),
            (ram.COURSE_SELECT_SHOWN, 1, ram.MAIN_RAM)])

        received_mode = MAXIMUM_MODE in {ITEM_NAMES.get(ap_id) for ap_id in item_ids}
        wanted_unlocks = unlocks[0] | ram.MAXIMUM_MODE_BIT if received_mode else unlocks[0] & ~ram.MAXIMUM_MODE_BIT
        if wanted_unlocks != unlocks[0]:
            await bizhawk.guarded_write(ctx.bizhawk_ctx, [(ram.MODE_UNLOCKS, [wanted_unlocks], ram.MAIN_RAM)],
                                        [(ram.MODE_UNLOCKS, unlocks, ram.MAIN_RAM)])

        won = set()
        for rank in RANKS:
            level = maximum_won_level(progress[rank.index], self.written_progress[rank.index])
            if level is not None:
                won.add(maximum_level_location_id(rank, level))
            if progress[rank.index] != self.written_progress[rank.index]:
                self.written_progress[rank.index] = None  # won (seen above), or a save loaded: written again on the map
        new_checks = won & set(ctx.server_locations) - ctx.locations_checked
        if new_checks:
            ctx.locations_checked |= new_checks
            await ctx.check_locations(new_checks)

        if course_shown[0] == ram.COURSE_SELECT_SHOWN_VALUE:
            ranks = (await bizhawk.read(ctx.bizhawk_ctx, [(ram.COURSE_RANKS, 1 + len(RANKS), ram.MAIN_RAM)]))[0]
            wanted = course_ranks(item_ids)
            signature = ranks[0] < len(RANKS) and ranks[1] == ram.RANK_AVAILABLE and set(ranks[2:]) <= {0, 0xFF}
            if signature and ranks[2:] != wanted:
                await bizhawk.guarded_write(
                    ctx.bizhawk_ctx, [(ram.COURSE_RANKS + 2, wanted, ram.MAIN_RAM)],
                    [(ram.COURSE_SELECT_SHOWN, course_shown, ram.MAIN_RAM), (ram.COURSE_RANKS, ranks, ram.MAIN_RAM)])

        cells_address = int.from_bytes(cells, "little") - ram.DS_MAIN_RAM_START
        on_map = (map_shown[0] == ram.MAXIMUM_MAP_SHOWN_VALUE and rank_index[0] < len(RANKS)
                  and 0 < cells_address < ram.DS_MAIN_RAM_SIZE)
        if on_map and not self.was_on_maximum_map:
            self.maximum_cursor_pending = True
        self.was_on_maximum_map = on_map
        if not on_map:
            self.maximum_cursor_pending = False
            return
        rank = RANKS[rank_index[0]]
        playable = maximum_playable(rank, item_ids)
        guard = [(ram.MAXIMUM_MAP_SHOWN, map_shown, ram.MAIN_RAM), (ram.MAXIMUM_RANK, rank_index, ram.MAIN_RAM),
                 (ram.MAXIMUM_CELLS, cells, ram.MAIN_RAM)]
        table = (await bizhawk.read(
            ctx.bizhawk_ctx, [(cells_address, ram.MAP_CELL_COUNT * ram.MAP_CELL_SIZE, ram.MAIN_RAM)]))[0]
        corrections = reachable_corrections(rank.cells, playable, table[ram.MAP_CELL_FLAGS_OFFSET::ram.MAP_CELL_SIZE])
        if corrections:
            flag_address = cells_address + ram.MAP_CELL_FLAGS_OFFSET
            await bizhawk.guarded_write(
                ctx.bizhawk_ctx,
                [(flag_address + cell * ram.MAP_CELL_SIZE, [flag], ram.MAIN_RAM) for cell, flag in corrections.items()],
                guard + [(cells_address, table, ram.MAIN_RAM)])

        if self.maximum_cursor_pending:
            target = maximum_target(rank, playable, ctx.locations_checked)
            if target is None or target == cursor[0]:
                self.maximum_cursor_pending = False
            else:
                await bizhawk.guarded_write(ctx.bizhawk_ctx, [(ram.MAXIMUM_CURSOR, [target], ram.MAIN_RAM)], guard)
                return
        # The level under the cursor becomes the frontier: winning it adds one to the progress.
        if cursor[0] in rank.cells:
            level = rank.cells.index(cursor[0]) + 1
            if level in playable and progress[rank.index] != level - 1:
                address = ram.MAXIMUM_PROGRESS + rank.index
                if await bizhawk.guarded_write(ctx.bizhawk_ctx, [(address, [level - 1], ram.MAIN_RAM)],
                                               guard + [(ram.MAXIMUM_CURSOR, cursor, ram.MAIN_RAM),
                                                        (address, progress[rank.index:rank.index + 1], ram.MAIN_RAM)]):
                    self.written_progress[rank.index] = level - 1
            elif level in playable:
                self.written_progress[rank.index] = level - 1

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

    async def cycle_cursor(self, ctx: BizHawkClientContext, story: Story, record: bytes, held: int,
                           guard: list[tuple[int, bytes, str]]) -> None:
        """R / L on a story map: the cursor goes to the next / previous open level not won yet (levels received
        may not be linked to the others on the map)."""
        step = 1 if pressed(self.previous_keys, held, ram.KEY_R) else -1 if pressed(self.previous_keys, held,
                                                                                    ram.KEY_L) else 0
        if not step:
            return
        cursor = (await bizhawk.read(ctx.bizhawk_ctx, [(ram.STORY_CURSOR, 1, ram.MAIN_RAM)]))[0]
        cell = cycle_open_cell(record, story, cursor[0], step)
        if cell is not None and cell != cursor[0]:
            await bizhawk.guarded_write(ctx.bizhawk_ctx, [(ram.STORY_CURSOR, [cell], ram.MAIN_RAM)], guard)

    async def announce_items(self, ctx: BizHawkClientContext) -> None:
        if self.announced is None:
            self.announced = len(ctx.items_received)  # items received before this session were already shown
        for item in ctx.items_received[self.announced:]:
            await bizhawk.display_message(ctx.bizhawk_ctx, f"Received {ITEM_NAMES.get(item.item, item.item)}")
        self.announced = len(ctx.items_received)

    async def death_link(self, ctx: BizHawkClientContext) -> None:
        """A battle lost sends a death; a death received knocks out the player's fighters in the current or next
        battle (the game then shows "LOSE")."""
        if not (ctx.slot_data or {}).get("death_link"):
            return
        if "DeathLink" not in ctx.tags:
            await ctx.update_death_link(True)
            self.previous_death_link = ctx.last_death_link
        if self.previous_death_link != ctx.last_death_link:
            self.previous_death_link = ctx.last_death_link
            self.death_pending = True
        phase_raw, slots = await bizhawk.read(ctx.bizhawk_ctx, [
            (ram.FIGHT_PHASE, 1, ram.MAIN_RAM),
            (ram.PLAYER_FIGHTERS, ram.FIGHTER_SLOT_SIZE * (ram.FIGHTER_SLOTS - 1) + 4, ram.MAIN_RAM)])
        phase, hp = phase_raw[0], fighters_hp(slots)
        if battle_lost(self.previous_phase, phase, hp):
            if self.ignore_next_defeat:
                self.ignore_next_defeat = False  # the defeat came from a received death
            else:
                await ctx.send_death(f"{ctx.player_names[ctx.slot]} lost a battle.")
                self.previous_death_link = ctx.last_death_link
        self.previous_phase = phase
        if self.death_pending and phase == ram.FIGHT_ON and any(hp):
            writes = [(ram.PLAYER_FIGHTERS + slot * ram.FIGHTER_SLOT_SIZE, [0, 0], ram.MAIN_RAM)
                      for slot in range(ram.FIGHTER_SLOTS)
                      if int.from_bytes(slots[slot * ram.FIGHTER_SLOT_SIZE + 2:][:2], "little")]
            if await bizhawk.guarded_write(ctx.bizhawk_ctx, writes, [(ram.FIGHT_PHASE, phase_raw, ram.MAIN_RAM)]):
                self.death_pending = False
                self.ignore_next_defeat = True
