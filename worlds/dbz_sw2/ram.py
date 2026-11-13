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

MODE_UNLOCKS = SAVE_IMAGE + 0x1F2
"""Byte of the save's unlock flags holding MAXIMUM_MODE_BIT."""
MAXIMUM_MODE_BIT = 0x10
"""Maximum mode shows on the mode menu (instead of "???")."""
MAXIMUM_PROGRESS = SAVE_IMAGE + 0x1E4
"""One byte per rank (Novice, Hard, Mania): levels cleared. Winning the level just after them (the "frontier") adds
one; the map built when it shows lets the cursor reach the levels up to the frontier."""
MAXIMUM_MAP_SHOWN = 0x0DE55C
"""MAXIMUM_MAP_SHOWN_VALUE while a Maximum map is on screen, 0 elsewhere (fights included)."""
MAXIMUM_MAP_SHOWN_VALUE = 0xFF
MAXIMUM_RANK = 0x0DE558
"""Rank of the Maximum map on screen (0 Novice, 1 Hard, 2 Mania)."""
MAXIMUM_CURSOR = 0x0DE56C
"""Cell of the Maximum map cursor; writing it moves the cursor (and the "LEVEL n" label), and A starts that level."""
MAXIMUM_CELLS = 0x0DE588
"""u32: DS address of the cells of the Maximum map on screen, same layout as MAP_CELLS (CELL_REACHABLE included)."""
COURSE_SELECT_SHOWN = 0x0DE59C
"""COURSE_SELECT_SHOWN_VALUE while the rank choice of Maximum mode is on screen."""
COURSE_SELECT_SHOWN_VALUE = 0xFF
COURSE_RANKS = 0x1284E0
"""On the rank choice: its cursor (0 to 2), then one byte per rank, 0xFF if it can be chosen (Novice, Hard, Mania).
Set from the progress when the screen opens, read when a rank is chosen. It sits in a screen object (same address in
every test, also when coming back from a map): the client checks this layout before writing."""
RANK_AVAILABLE = 0xFF

# Battles (research/ram_map.md, "Combat" and "DeathLink").
FIGHT_PHASE = 0x0DD4C5
"""Step of the battle: FIGHT_ON while the fighters fight (story and Maximum), FIGHT_OVER once a side is knocked out
(win or loss), then other values (2 on the Game Over screen of Maximum mode); 0 outside battles."""
FIGHT_ON = 0x07
FIGHT_OVER = 0x11
PLAYER_FIGHTERS = 0x107812
"""Player's 3 fighter slots, FIGHTER_SLOT_SIZE apart: u16 HP then u16 max HP; an empty slot holds 0 / 0. Writing 0
HP to every fighter during a battle makes the game show "KnockOut!! LOSE"."""
FIGHTER_SLOT_SIZE = 0x2D8
FIGHTER_SLOTS = 3

HELD_KEYS = 0x0DD4E0
"""Buttons held (u16, 1 = held, bits of the DS keypad): KEY_R 0x100, KEY_L 0x200. Found by memory photos with L, R
and Up held on a story map; L and R do nothing on a story map in the game, the client uses them to move the cursor."""
KEY_R = 0x100
KEY_L = 0x200
