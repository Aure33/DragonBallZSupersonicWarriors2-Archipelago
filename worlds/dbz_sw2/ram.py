"""Memory map of Dragon Ball Z: Supersonic Warriors 2, EU release (game code ADBP, revision 0).

Addresses are offsets in BizHawk's "Main RAM" domain (DS address minus 0x02000000).
Every value comes from research/ram_map.md, which records how and when it was found.
"""
MAIN_RAM = "Main RAM"

ROM_HEADER_COPY = 0x3FFE00
"""Copy of the cartridge header made by the DS at boot."""
EXPECTED_HEADER = b"DRAGONBALLZ2ADBPB2"
"""Title, game code and maker code of the supported release (first 18 bytes of the header)."""

SAVE_IMAGE = 0x0DD5B4
"""The 0x200-byte save block the game works on (header b"DBZ2"); it is written to the cartridge after a story win."""
SAVE_MAGIC = b"DBZ2"

STORY_RECORDS = SAVE_IMAGE + 0x74
"""15 story records of STORY_RECORD_SIZE bytes, in the order of the scripts in romdata/scene/script.bin."""
STORY_RECORD_SIZE = 0x18
TECHNIQUES_SIZE = 2
"""The record starts with the story's technique mask (u16): one bit per technique learned, unused bits set."""
LEVEL_STATES_OFFSET = 0x04
"""One byte per level of the story map from here (20 bytes)."""
LEVEL_LOCKED, LEVEL_OPEN, LEVEL_WON = 0, 3, 5
"""Level states seen in game: the game opens the next levels (3) when one is won (5)."""

STORY_MAP_SHOWN = 0x0DE500
"""STORY_MAP_SHOWN_VALUE while a story map is on screen (reached from the story wheel or after a fight), 0 elsewhere."""
STORY_MAP_SHOWN_VALUE = 0xFF
MAP_CELLS = 0x0DE514
"""u32: DS address of the cells of the story map on screen (MAP_CELL_COUNT records of MAP_CELL_SIZE bytes, one per
cell), built from the story record when the map shows. The game keeps them up to date after a win, not the client's
changes to the record."""
DS_MAIN_RAM_START = 0x02000000
DS_MAIN_RAM_SIZE = 0x400000
MAP_CELL_COUNT = 20
MAP_CELL_SIZE = 12
MAP_CELL_FLAGS_OFFSET = 8
"""Byte of a cell: its links to the next cells (low 4 bits) and CELL_REACHABLE."""
CELL_REACHABLE = 0x10
"""Set on the cells of the open and won levels: the cursor only moves to those cells."""
PLAYABLE_STATES = (LEVEL_OPEN, 4, LEVEL_WON)
"""Level states the game lets the player start (4 is a won level too)."""
SHOWN_STORY = 0x0DE4F4
"""Story of the map on screen, as an index into the story records."""
STORY_CURSOR = 0x0DE508
"""Cell of the story map cursor (row * 5 + column); writing it moves the cursor, and A starts that level."""

CHARACTERS = SAVE_IMAGE + 0x1DC
"""u32: one bit per unlocked character (data.CHARACTER_BITS); a story other than the first seven shows on the story
wheel once one of its characters is unlocked."""
NEW_CHARACTERS = SAVE_IMAGE + 0x1E0
"""u32: same bits, set together with CHARACTERS when the game unlocks a character (its "new" mark)."""
