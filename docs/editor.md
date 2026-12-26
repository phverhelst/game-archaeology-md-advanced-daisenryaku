# Map and scenario editor

A complete editor, hidden, left in the cartridge. It makes the map, the sides and the starting units, then saves it all as a game.

## Getting in

In the main menu: right, left, then STANDARD. A line エディト (*edito*) is added at the bottom (`$6304`).

- Without loading anything: 64 × 64 cells of plain and record `$7EEB8`, that is eight player sides with 32 units and 10,000 in funds, each alone against all, from 1 September 1939, for 200 turns.
- After ロード (*rōdo*): the game's scenario opens with its map and its units. It is the quickest way to make a variant of it.

## Two modes

`$FFCDE6` is 0 during a game, 1 for terrain, 2 for units (`$86BE`).

| Button | Effect |
|---|---|
| B | terrain mode, and choice among the 68 cell types |
| Start | unit mode; pressing again moves to the next side |
| A, terrain mode | places the chosen terrain |
| A, unit mode | empty cell: produce a unit; occupied cell: 処分 (*shobun*), remove it |
| C | whole map; C again: menu; C again: second menu |

In the first menu, 設定 (*settei*) opens the screen of the sides. In the second, 記録 (*kiroku*) saves and loads, 操作 (*sōsa*) says who plays.

## Players and computer

操作 gives three states to each of the eight sides: USER, COM or NOT (absent). All combinations are allowed: several players without the computer, alone against it, or mixed. Players pass the pad around. The game does not let you leave this screen if only allies remain (`$B80A`).

The computer needs no setting: it assigns the roles itself at the start of its turn.

## What can be set (`$698E`)

| Field | Values |
|---|---|
| Name of the side | 8 characters |
| Nation (P): chooses the models | 19 |
| Unit quota (Nn) | 0 to 64 |
| Funds | 1,000 to 30,000, by 1,000 |
| Alliances | one box per pair and per direction |
| Start | 1939 to 1945; days 1 to 28 only |
| Duration | 1 to 200 turns |
| Climate | 5 |
| Unit types (two bottom lines) | O allowed, X forbidden |

## The constraints

- **Map**: always 64 × 64. Nothing allows shrinking it; the neutral zone can serve as a border.
- **256 units in total**, unchecked; see the traps.
- **Models**: those of the side's nation. The list only shows those already out on the starting date, but in 開発表 (*kaihatsuhyō*, first menu) button C moves each type to the next model without looking at the date (`$FACA`): a 1945 fighter is possible in 1939.
- **Capital**: several can be placed, but the headquarters is the last one placed. Replacing its cell does not move it.
- **Victory**: no condition of one's own. Capitals and duration, as in the game.
- **No mission orders and no chaining**: no home-made campaign.
- **Saving**: in one of the four slots of the saved games, under the name USERMAKE. It is not a separate format.

Conversely, the editor checks almost nothing. Production costs nothing there ([what money sets](economy.md#in-the-editor)), can be done anywhere and ignores the terrain: a tank can start in the open sea.

## Playing your scenario again

Two ways of loading, two results:

- **CONTINUE** resets `$FFCDE6` to 0: the save becomes a normal game.
- **記録 → ロード from the editor** keeps `$FFCDE6`: you go on editing.

The editor also opens a campaign save, which can then be resumed as a campaign: Sega writes so, we have not tried it.

Saving the game in progress in the same slot therefore erases the scenario. Keep a copy of it.

## Three traps

1. **Set the quotas first.** The armies are stored end to end, and the screen of the sides recomputes their starts (`$6A22`) without moving the units. Taking B1 from 32 to 40 gives B1 the first units of B2.
2. **Do not exceed 256.** The total is held in one byte. With 8 × 64, it wraps to zero at the fifth side: B1 and G1 then have the same army. With 264, the last eight slots fall on the records of the sides (`$FFC800`); effect not studied.
3. **Return to the first side before saving.** The game resumes with the side displayed. Saved on B2, the scenario begins with B2, and B1 loses its first day.

## Verification

`python3 tests/test_editor.py ROM` plays all this with the pad: creation, save, console switched on again, resume, reload, traps 1 and 2. Eleven points out of eleven. Trap 3 was seen once on screen, outside this test. The limits of the fields are read in the code (`$7A94` to `$7B7E`).

The access code is known: [Sega](https://www.sega.jp/fb/album/10_add/tech.html) gives it, with the use of 開発表, and so does [The Cutting Room Floor](https://tcrf.net/Advanced_Daisenryaku:_Deutsch_Dengeki_Sakusen). The limits and the traps come from our reading.
