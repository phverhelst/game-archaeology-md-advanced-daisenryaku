# The architecture of the game

How 133 KB of program run a wargame of 256 units on 4,096 cells. This page first shows how the game **works**, then how its data is stored.

Each choice is marked **idea** if it would hold on another machine, or **machine** if it answers a constraint of the Mega Drive.

## Overview

```mermaid
flowchart TD
  subgraph P[Main program]
    T["Turn loop $865A"] -->|"player's side"| J["MapLoop $86BE"]
    T -->|"computer's side"| O["ComputerTurn $19E7A"]
    J -->|"5 states, menus"| C["Commands: move, attack, capture…"]
    O -->|"about thirty passes"| C
    C --> R["Rules: reach $193E2, combat, terrain"]
    C --> E["State: map, units, sides"]
    C --> A["WaitFrame $5AC6"]
  end
  A -->|"job $FF0110, flag $FF0120"| I
  subgraph I[Interrupt, every frame]
    V["palettes, sprites, tiles"] --> M["pads, randomness"]
  end
  P -->|"sound number"| Z["Z80: sound driver"]
```

| Element | Role here |
|---|---|
| 68000 at 7.67 MHz | the whole game: rules, computer, display, saves, modem |
| Z80 at 3.58 MHz | sound, and nothing else ([detail](sound.md)) |
| Video processor | two planes of 64 × 64 tiles, sprites, 320 × 224 display |
| 64 KB of RAM | the state of the game and the picture being prepared |
| 32 KB on battery | four saves, the modem's phone book |
| 1 MB ROM | visible in one piece: no bank switching on the 68000 side |

# How it works

## 1. Start-up

`$224` checks the console, writes "SEGA" for the recent models and clears the memory. `$31E` sets up the video (`$4FC0`), the pads, the sound driver (`$3F2`), tests the modem (`$FA006`) and moves on to the introduction (`$54A`), then to the menu (`$5EAA`).

All processor errors lead to `$200`, an empty loop. A red-screen routine exists (`$206`), but the vectors do not refer to it.

## 2. Time: one frame, one job

*Idea.* As in Phantasy Star, the video interrupt is the only clock. The program prepares everything in memory, raises the flag `$FF0120` and loops in `$5AC6` until the interrupt clears it. The interrupt (`$518C`, 60 times per second):

1. hands over to the modem if it is active (`$FF0040`);
2. sends the palettes by direct transfer;
3. runs one of the seven jobs chosen by `$FF0110` (`$523E`): map, combat, presentation…;
4. reads the pads (`$50F0`), advances the randomness (`$5AF4`) and the countdown `$FF0150`.

Two consequences:

- **If a computation takes long, nothing breaks.** Several jobs test the flag and do nothing when it is down. The computer thinks for ten minutes without the music missing a beat.
- **Randomness depends on time.** The seed also advances at every frame. The same move, played a sixtieth of a second later, gives another result.

## 3. Control: no modes, a stack

*Idea.* Phantasy Star has a central loop and twenty numbered modes. Here there are none: each screen is a routine that waits, reads the buttons and calls the next one. Going back is a plain return.

One problem remains: how to leave at once a screen opened from five others? The game notes the height of the stack in `$FFCDA6` at three places (main menu `$5EAA`, STANDARD menu `$6146`, start of turn `$865A`), and eight places restore it to that height, then jump elsewhere. That is what happens when you load a game, surrender, win, lose or interrupt the computer.

It is a hand-made `try` / `throw`. Practical, but invisible to the routines it crosses, which never finish.

## 4. The game turn

The loop (`$865A` to `$8698`):

1. the side plays: `$86BE` if it is human, `$19E7A` otherwise;
2. `$899A`: surrounded capital, fuel of the planes, units ready again;
3. `$8C1A`: next side; after the eighth, `$8D5E` changes the day: victory limit, repaired towns, date, weather, units drowned by the thaw, income;
4. fog, music and screen of the new side, and round again.

An absent side is skipped. So there is a single engine for one player, eight players, or a game of the computer against itself.

## 5. The commands

When the player acts on the map, `$FFCD48` says what is expected of them. The buttons go through two small jump tables, `$A666` to confirm and `$A686` to cancel.

| State | Expected | Set by |
|---|---|---|
| 0 | nothing: choose a unit or a cell | end of an action |
| 1 | a cell to go to | 移動 (`$AADA`) |
| 2 | a cell to take off to | 発進 (`$C302`) |
| 3 | a distant goal | 設定 (`$CB20`) |
| 4 | a cell to bomb | 爆撃 (`$B126`) |

*Idea.* **A menu line is a piece of data**: 10 bytes with a condition, the address of the text and that of the routine to run (`$7C4E`). Before opening the menu, `$AA2A` raises one bit per possible command, and forbidden lines are not displayed. Adding a command means adding a line and a bit.

**Cancelling** relies on a copy: the record of the chosen unit is kept in `$FFD000` (`$CA90`). Two other slots, `$FFD020` and `$FFD040`, serve for merging and take-off.

## 6. The computer plays with the same commands

*Idea.* `$19E7A` has no rules of its own. It chooses a unit and a goal, then calls the player's routines: 22 calls to the commands, 11 to combat, 7 to movement. It therefore cannot make an illegal move. See [computer](computer.md).

**It can be interrupted.** At the end of each action (`$C6B0`), if A, B or C is pressed, the game cuts its reasoning short, opens the menu, then runs `$19E7A` again **from the start**. Nothing is lost, because nothing was kept: the units that have already played carry their mark and are skipped.

## 7. Animated objects

Cursor, visible units, windows and fighters are 60 records of 64 bytes in `$FFD100`. Each holds the address of its behaviour, a timer, a position and a speed. `$1405A` walks through them at every frame and builds the sprite list from them. Free slots are chained together (`$14432`, `$14444`): taking one requires no search.

It is the only place in the game where memory is "allocated". Everything else is at a fixed address.

## 8. Where the time goes

Measured by running the original game and counting the cycles of the 68000 (128,005 per frame).

| Situation | Waiting | Interrupt | Game |
|---|---|---|---|
| Map, idle | 84% | 4% | 12% |
| Map, cursor and scrolling | 65% | 6% | 29% |
| Computer's turn, Urals | 4% | 3% | 93% |

On the player's side, the machine rests. Even idle, half of the "game" share goes into walking through the 60 objects, almost all of them empty.

### Why the computer is slow

Scenario 36, the Urals, first day, all sides played by the computer: **21 minutes**, 12 of them for the four enemy sides. The display has nothing to do with it. The top items:

| Routine | Share | Work |
|---|---|---|
| `InitReach` `$198E4` | 26% | prepares the movement grids |
| `SortCells` `$19420` | 11% | reads the grid again, then the 256 units |
| `TryStep` `$19894` | 10% | tries a step: the useful computation |
| `SixNeighbours` `$1999C` | 5% | |
| `BestCell` `$1F36C` | 5% | |

The first two redo **the 4,096 cells at every reach computation**, even for infantry moving two cells: 0.09 then 0.035 seconds, about 3,600 times in the day. For each cell, `InitReach` does one multiplication and two table reads, whereas the result depends only on the cell type, the movement mode and the ground.

**Trial.** We rewrote this routine and the first loop of `SortCells`, in 238 bytes: a table of 256 bytes built once per call, then a plain translation. The grids obtained are identical over 400 draws for each, so the computer reasons with the same data.

| Scenario, first day | Original | Rewritten | Gain |
|---|---|---|---|
| 14 | 742 s | 506 s | 32% |
| 34 | 973 s | 720 s | 26% |
| 36, Urals | 1,249 s | 913 s | 27% |

(Average of three games; randomness makes them vary by a few percent.)

The author explained that reducing the search would have [weakened the computer](press.md). That is true of the search. This quarter is not part of it. It does not change everything either: the enemies of the Urals still take nine and a half minutes.

## 9. Who calls whom

Direct calls from one domain to another, counted in the code:

| Domain | Is called | Calls |
|---|---|---|
| Texts and menus | 555 | 5 |
| Video library, decompression, randomness | 328 | 1 |
| Turns and map | 153 | 157 |
| Drawing and staging | 100 | 100 |
| Commands | 99 | 233 |
| Towns, tables, settings | 38 | 340 |
| Units and spotting | 34 | 10 |
| Combat | 27 | 145 |
| Movement | 26 | 2 |
| Presentation | 2 | 259 |
| Computer | 1 | 51 |

The bottom layer is clean: texts, library and movement serve without asking for anything, and the computer has a single front door. The middle is less so: commands, combat, turns and map call each other both ways, and the rules open text windows themselves. Separating combat from its display would require cutting it up.

## 10. Building a similar game, in order

1. start-up, interrupt, frame wait, pads, randomness;
2. decompression, texts, windows, menus as data;
3. map, drawing of the cells, cursor, scrolling;
4. records of units and sides, rule tables;
5. movement reach, then commands and cancelling;
6. combat, capture, resupply;
7. turn loop, day, weather, income, save;
8. fog;
9. computer, which only uses what comes before;
10. scenarios, campaign, editor, modem.

The computer comes almost last because it plays with the player's commands.

# How the data is stored

## The map

**A grid of 64 × 64 bytes, in `$FFA000`.** The address of a cell is `$FFA000 + Y × 64 + X`.

The byte is a cell type, from 0 to 68: plain, forest, town of side B1, bridge… Bit 7 puts the cell out of play. All maps have this size; smaller ones are surrounded by cells out of play, and the scenario record gives the useful bounds.

The type contains no picture. Three tables translate it:

| Table | Gives |
|---|---|
| `$2AB3A` | the ground, depending on mud, snow or frost: movement cost and protection |
| `$19B7C` | the nature and the owner: `$80` town, `$90` airfield, `$A0` capital, `$B0` port, plus the number of the side, or 8 if nobody |
| `$38332`, `$4342A` | the drawing: fixed, or chosen from the six neighbours (roads, rivers, coasts) |

Taking a town comes down to changing the byte of its cell. Its durability is kept apart, in `$FFC900`: one value per structure (town, airfield, port, bridge), in the order of the map.

### The hexagons

The grid is rectangular in memory. Odd rows are shifted by half a cell to the right, on screen and in the computations. The six neighbours of a cell are therefore found by adding to its address:

| Row | Neighbours |
|---|---|
| even | −65, −64, −1, +1, +63, +64 |
| odd | −64, −63, −1, +1, +64, +65 |

The distance (`$F53A`) is computed in half-columns: with `a = 2X + (Y odd)`, dx the difference in `a` and dy the difference in rows, it equals dy if dy ≥ dx, otherwise (dx + dy) ÷ 2.

## The units

**A unit is a record of 24 bytes, in `$FFB000`, which contains its coordinates.** The map does not know who occupies it: to find the unit on a cell (`$12630`), the game walks through the list.

| Byte | Content |
|---|---|
| `$00`, `$01` | Y, X; Y = `$FF`: free slot, `$FE`: in reserve |
| `$02-$03` | model number (690 records of 34 bytes in `$2B1F2`) |
| `$04` | bits 0-3: vehicles; 4: aboard another; 5: carries someone; 6: resupplied this turn; 7: has played |
| `$05` | fuel |
| `$06-$09` | ammunition of the four weapons |
| `$0A-$0D` | passengers: their rank in the army, `$FF` if empty |
| `$0E` | experience, 0 to 250 |
| `$0F` | side |
| `$10-$11` | bit 15: hidden; 13-14: loadout; 12: on the march; 0-11: target cell, Y × 64 + X |
| `$12-$15` | not saved; meaning unknown |
| `$16-$17` | role given by the computer |

256 slots in total. Each side receives a slice, cut to the scenario's maximum number of units; its record keeps the address of the start.

## The sides

Eight records of 32 bytes in `$FFC800`: `+0` funds, `+4` address of its units, `+8` maximum number, `+9` 0 absent, 1 player, 2 computer, `+$A` music, `+$B` alliances (one bit per side), `+$C` capital (Y, X), `+$F` nation, `+$10` name, `+$18` automatic orders.

The player and the computer go through the same routines for combat, movement and purchases. Only byte `+9` decides whether the turn waits for the pad or calls `$19E7A` ([detail](computer.md)).

## The movement computation

It works on three other grids of 64 × 64 bytes, laid out like the map:

| Grid | Content |
|---|---|
| `$FF6000` | cost of entering each cell, for the unit and the ground of the moment |
| `$FF5000` | expense to reach it, 255 if out of reach |
| `$FF7000` | marks: stop allowed, enemy zone, boarding… |

The same index Y × 64 + X serves everywhere. The computation starts from the unit's cell and spreads from neighbour to neighbour, with a queue in `$FF4500` ([detail](movement.md)). The computer adds its own grid of scores in `$FF3000`.

## RAM

| Address | Content |
|---|---|
| `$FF0000` | display variables, randomness (`$FF0020`), buttons, palettes (`$FF0300`), sprites (`$FF0400`) |
| `$FF0800` | the computer's variables |
| `$FF1000-$FF7FFF` | computation grids and buffers; also used to decompress pictures |
| `$FF8000`, `$FF9000` | screen planes being prepared |
| `$FFA000` | map |
| `$FFB000` | units |
| `$FFC800` | sides |
| `$FFC900` | durability of the towns |
| `$FFCA00` | available models |
| `$FFCC00` | state of the game: side, date, scenario, settings |
| `$FFCD00` | state of the interface: cursor, chosen unit, menu |
| `$FFD000`, `$FFD100` | copy for cancelling, animated objects |
| `$FFFF00` | top of the stack |

These shared buffers explain the modem bug: a decompressed picture overwrites the saved game while it is being sent ([detail](modem.md)).

## Saving

Four slots of `$5500` addresses in `$200003`, one byte out of two: the state of the game, the map, 256 units of 20 bytes, the sides, `$FF4000` and the models, each with its checksum. A 64-byte signature.

## The data

Pictures go through Nemesis and Enigma, maps and long texts through an LZSS. The rules (units, weapons, terrains, costs, the computer's tastes) are tables read in place: changing the game mostly means changing tables. See [cartridge](cartridge.md).

# Reliability

| Statement | Support |
|---|---|
| Times, share of the routines, rewritten loops | measured, `python3 tests/test_timing.py ROM 36`; first day only, three heavy scenarios |
| Map, units, movement, combat | compared with the game, see each page |
| Game turn, states, stack, menus, interruption of the computer | read in the code |
| Calls between domains | counted on direct calls; jump tables are not included |
| Idea or machine, order of construction | interpretation |

Out of 1,484 entry points, 788 have a name and 383 have been rewritten, or executed separately and compared with the game. The rules and the computer are reproduced identically ([ruleset.md](ruleset.md)); the screen, the menus and the sound are understood, not rewritten. The map format has its own page: [maps.md](maps.md).
