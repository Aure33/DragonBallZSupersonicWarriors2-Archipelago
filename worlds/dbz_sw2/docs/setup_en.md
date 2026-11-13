# Dragon Ball Z - Supersonic Warriors 2 Setup Guide

## Required software

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 or newer
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.10 or newer (tested with 2.11.1, melonDS core)
- Your own dump of the European release of Dragon Ball Z: Supersonic Warriors 2 (game code `ADBP`, revision 0).
  Other releases are not supported.

## Installation

1. Install `dbz_sw2.apworld`: Archipelago Launcher > "Install APWorld". Whoever generates the multiworld needs it;
   the other players do not.
2. Fill in a YAML for "Dragon Ball Z - Supersonic Warriors 2" (template in the release, or Archipelago Launcher >
   "Generate Template Options") and generate the multiworld as usual. Custom worlds must be generated locally; the
   result can then be hosted on archipelago.gg or on your own computer.

## Connecting

1. Open your `AP_..._<your name>.apdbzsw2` file with the Archipelago Launcher ("Open Patch"). The first time, select
   your ROM when asked. The ROM itself is not changed: the file only lets the launcher start BizHawk.
2. BizHawk starts with the ROM and the connector script, and the BizHawk Client opens. Connect to the server and type
   your slot name.
3. Play from the game's own save of this ROM: BizHawk keeps one save per file name, so a new multiworld starts from a
   fresh save. Do not reuse a save where levels are already won: they would be sent as checks.

Keep the BizHawk Client open while you play: it opens the levels, characters and Maximum ranks you receive, and sends
your checks. Only one BizHawk Client can talk to BizHawk at a time.

## Playing

- **Story mode**: a level only opens when its item is received. When a map shows, the cursor goes to the first open
  level not won yet, and **R / L** move it to the next / previous open level not won yet (hold the button a short
  moment); levels the game opens by itself after a win stay out of reach. A story other than the first
  seven shows on the story wheel once one of its characters is received.
- **Maximum mode**: "Maximum Mode" shows the mode on the mode menu. If it arrives while the menu is on screen, leave
  the menu and come back. The ranks you received can be chosen after the team; on the map, the cursor goes to the
  first level received and not won yet, and only the received levels can be reached.
- **Techniques** ("Learned ..." messages) send a check too, skipped scenes included.
- Items received are shown in BizHawk's message area.

## Troubleshooting

- The client says it is waiting for BizHawk: check that `connector_bizhawk_generic.lua` runs in BizHawk's Lua
  console, and that no other BizHawk Client is open. If a client was closed while connected, restart BizHawk.
- A level won without a check: the client was not connected at that moment. Win the level again with the client
  connected.
