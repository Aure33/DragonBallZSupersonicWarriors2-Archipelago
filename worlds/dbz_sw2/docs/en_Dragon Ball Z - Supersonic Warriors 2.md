# Dragon Ball Z - Supersonic Warriors 2

## What does randomization do to this game?

Each character's story is a map of battles. In the original game, winning a battle opens the next ones. Here, a
level only opens when its item is received from the multiworld, and winning a level sends a check.

All 15 stories are included: winning each of the 155 levels sends a check, and so does learning each of 72
techniques (the "Learned ..." messages of the stories; 4 others, learned in "what if" scenes, are not included yet).
A technique is learned in the scene before or after the fight of a level, or in the ending after it. Level 1 of each story is open from the start. Seven stories show on the
story wheel from the start (Goku, Gohan, Krillin, Piccolo, Vegeta, Trunks, Gotenks); each of the eight others shows
once one of its characters is received:

| Story | Character items |
|---|---|
| Ginyu | Ginyu Force |
| Frieza | Frieza |
| Dr. Gero | Dr. Gero |
| Android #18 | Android #18 |
| Cell | Cell (Second Form) or Cell (Complete) |
| Buu | Buu (Good) or Buu (Evil) |
| Cooler | Cooler |
| Broly | Broly |

The other 18 characters are items too: they add fighters for Maximum mode teams and the other modes.

A level received may not be linked to the levels already won: when its map shows, the cursor goes to it by itself,
and R / L move it to the next / previous level received and not won yet.

## Maximum mode

Each of the 60 Maximum levels (20 per rank: Novice, Hard, Mania) sends a check when won. "Maximum Mode" shows the mode
on the mode menu (leave the menu and come back if it was received while the menu was on screen) and opens the Novice
rank; "Maximum Hard Rank" and "Maximum Mania Rank" open the other ranks. Level 1 of a rank is open with the rank, the
others with their item ("Maximum Novice - Level 10"...): a level received can be played without the ones before it.
When the map shows, the cursor goes to the first level received and not won yet.

## What is the goal?

Set by the Goal option: win the last level (the one with the highest number) of every story (or of as many stories as
`stories_required` asks for, any of them), only of Goku's story, or level 20 of Maximum mode's Mania rank.

## What does another world's item look like in this game?

Nothing changes on screen: the level you won is marked as won, and BizHawk shows the items you receive.

## Options

- **Goal**: `all_stories` (default), `goku_story` or `maximum_mania`.
- **Stories Required** (1 to 15, default 15): with `all_stories`, how many stories must be finished.
- **Maximum Mode** (default on): include Maximum mode (60 locations, the mode, its ranks and levels as items). Off:
  Maximum mode is left as in the original game. Always on with `maximum_mania`.
- **DeathLink**: losing a battle (every fighter of your team knocked out) sends a death; a death received knocks out
  your team in the current battle, or in the next one.
