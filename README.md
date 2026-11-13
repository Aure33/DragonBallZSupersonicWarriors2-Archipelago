# Dragon Ball Z: Supersonic Warriors 2 — Archipelago

An [Archipelago](https://archipelago.gg) world for **Dragon Ball Z: Supersonic Warriors 2** (Nintendo DS, 2005),
played on [BizHawk](https://tasvideos.org/BizHawk) with Archipelago's BizHawk Client.

Story levels, characters and Maximum mode ranks and levels are shuffled with the other games of your multiworld. The
game itself is not modified: the client reads and writes the game's memory while you play.

## Quick links

| | |
|---|---|
| **Download** | [Latest release](../../releases/latest): `dbz_sw2.apworld` and a YAML template |
| **Setup guide** | [English](worlds/dbz_sw2/docs/setup_en.md) · [Français](worlds/dbz_sw2/docs/setup_fr.md) |
| **Game page** (what is randomized, options, goals) | [English](worlds/dbz_sw2/docs/en_Dragon%20Ball%20Z%20-%20Supersonic%20Warriors%202.md) |
| **YAML template** | [examples/](examples/) (or Archipelago Launcher > "Generate Template Options") |
| **Changelog** | [CHANGELOG.md](CHANGELOG.md) |
| **Report a bug** | [Issues](../../issues/new/choose) |

## Features

- **287 locations**: the 155 levels of the 15 stories, 72 techniques learned in the stories, and the 60 levels of
  Maximum mode (Novice, Hard and Mania).
- **Every level is an item**: winning a level no longer opens the next ones; a level received can be played right
  away, without the levels before it, in story mode and in Maximum mode alike.
- **All 28 unlockable characters** are items; the 8 stories that are hidden at first show once one of their
  characters is received.
- **Maximum mode** and its Hard and Mania ranks are items too.
- **Goals**: the last level of every story (or of a number of them), of Goku's story only, or level 20 of Maximum
  mode's Mania rank. Maximum mode can be left out for a shorter game.
- **DeathLink**: a battle lost sends a death; a death received makes you lose the current battle.

## Requirements

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) **0.6.8** or newer.
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) **2.10** or newer (tested with 2.11.1, melonDS core).
- Your own ROM of the **European release** (game code `ADBP`, revision 0). Other releases are not supported.

## How to play (short version)

1. Install `dbz_sw2.apworld` (Archipelago Launcher > "Install APWorld"). Whoever **generates** the multiworld needs
   it; the other players do not.
2. Fill in a YAML (template in the release) and generate the multiworld as usual.
3. Open your `AP_..._<name>.apdbzsw2` file: BizHawk starts with your ROM and the connector script, and the BizHawk
   Client opens. Connect to the server and type your slot name.

The [setup guide](worlds/dbz_sw2/docs/setup_en.md) has every step and the known limitations.

## Development

- World: [worlds/dbz_sw2/](worlds/dbz_sw2/). Research notes (in French): [research/](research/) — memory map,
  game data extracted from the ROM ([research/scripts/extract_story_data.py](research/scripts/extract_story_data.py)).
- Tests: link `worlds/dbz_sw2` into an Archipelago 0.6.8 checkout, then
  `AP_TEST_WORLDS=dbz_sw2 python -m pytest -q`; `python tools/mass_seeds.py --count 100` generates many varied seeds.
- No ROM, save file or extracted game data is stored in this repository.
