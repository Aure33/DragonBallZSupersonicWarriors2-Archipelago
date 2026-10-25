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
LEVEL_STATES_OFFSET = 0x04
"""One byte per level of the story map from here (20 bytes)."""
LEVEL_LOCKED, LEVEL_OPEN, LEVEL_WON = 0, 3, 5
"""Level states seen in game: the game opens the next levels (3) when one is won (5)."""

SCREEN = 0x0E1AB1
"""26 on a level map (story or Maximum), other values elsewhere."""
SCREEN_MAP = 26
MAP_KIND = 0x0DE300
"""0x40 on a story map, 0x20 on the Maximum map, other values elsewhere (10 snapshots of maps and other screens)."""
STORY_MAP_KIND = 0x40
SHOWN_STORY = 0x0DE4F4
"""Story of the map on screen, as an index into the story records."""
STORY_CURSOR = 0x0DE508
"""Cell of the story map cursor (row * 5 + column); writing it moves the cursor, and A starts that level."""
