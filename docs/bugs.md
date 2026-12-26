# Bugs and oddities of the game

By default, the rewritten rules reproduce them. Each one is fixed by its name ([ruleset.md](ruleset.md)):

```python
Game(rom, ram, corrections={'merging', 'byte'})     # or ALL_FIXES
```

## The rules

| Name | In the game | Fixed |
|---|---|---|
| `merging` | Hidden turn: merging does not average fuel, ammunition and experience | the average is always taken |
| `bridge` | The 50 durability points of a new bridge go to the cell of the engineers | they go to the bridge |
| `neutral_airfield` | A plane out of fuel parked on a neutral airfield crashes | it stays there |
| `glider` | A glider is spent even when the terrain does not call for one | only if it was used |
| `glider_g2` | The sixth side cannot land by glider on its own airfields | it can, like the others |
| `double_blast` | At an even distance, the atomic bomb razes some cells twice | only once |
| `durabilities` | Razing a capital already in ruins shifts the durability of every following building | each keeps its own |
| `byte` | Rounds × effectiveness is held in one byte: beyond 255, a strong weapon looks weak | the product is kept whole |
| `march` | An automatic march takes an occupied cell for a step: it falls back along another route, or believes it is over | it goes on next turn |

Details: [day](day.md), [skills](skills.md), [bombing](bombing.md), [combat](combat.md).

## The computer

| Name | In the game | Fixed |
|---|---|---|
| `loadout_read` | It reads the loadout in the model’s record, not on the unit | it looks at the unit |
| `retaliation` | It estimates retaliation with its own weapons | with the enemy’s |
| `infantry` | The spotting of infantry that threatens its towns is never called | such infantry is worth 40 instead of 10 |
| `score_wrap` | The score of the final choice wraps to zero after 255 | it is capped at 250 |
| `hidden` | Next to a hidden unit, it judges the previous target, and sometimes attacks it without a valid weapon | it only judges what it sees |
| `weapon` | It fires from afar with the weapon meant for the last enemy examined | with the one meant for the target |
| `false_glider` | Any equipment without effect passes for a glider | only a glider is one |
| `trains` | The movement mode of trains is read at a wrong address | distances are counted by road and rail |
| `airfields` | To buy a transport plane, it counts terrains instead of airfields | it counts airfields |
| `six` | No supplier when the ground army is a multiple of six | it buys one |
| `artillery_seen` | To avoid artillery, it sees through the fog and fears its allies | only visible enemies |
| `review` | That review stops after two absent units in a row | it goes to the end |
| `shelter` | The best shelter found on the march is written to the wrong place and ignored | it stops there |
| `neighbour` | It reads the memory of the next unit to know whether this is a plane | it reads the unit’s own record |
| `fourth_weapon` | To choose a loadout, it examines an enemy’s weapon | its own |
| `speed_read` | It chooses a plane’s loadout from the speed of another unit, a neighbouring truck or an unknown one | from the plane’s own |
| `full` | Without room for infantry, a transport always believes it is full | it counts its slots |
| `wharf` | The loading terrain filter reads the cell number | it reads the terrain |
| `self` | A unit can merge with itself: it doubles, or disappears | that is forbidden |
| `alert` | On alert, it looks for the artillery’s effectiveness in its name | in the weapon’s record |
| `eighteen` | To rule out occupied cells, it advances by 18 bytes instead of 24 | it rules out the right ones |
| `without_front` | With no unit to follow, trucks leave for an unrelated position | they stay where they are |
| `three` | A transport that drops three passengers does not end its turn | it does |

Details: [computer](computer.md).

## Which ones matter?

`python3 tests/test_bugs.py ROM 160` replays 160 real turns with and without each fix. The turn takes another course with `shelter` (145 times), `retaliation` (71), `review` (69), `eighteen` (33), `infantry` (29), `alert` (21), `artillery_seen` (14), `six` (7), `merging` (5), `wharf` (3), `full` and `without_front` (2), `bridge`, `airfields` and `self` (1).

The others changed nothing in this sample. For `glider`, `glider_g2`, `double_blast`, `durabilities`, `march` and `false_glider`, the situation did not even arise: these fixes are written, but not exercised. `speed_read` was found after this measurement.

## Known, without a fix

- The computer never launches its V-2s: the routine waits for a player to choose the target.
- How badly a unit needs supplies is computed, then erased: suppliers go to the nearest, not to the most urgent.
- A misfiled picture freezes the console when the Me 163C enters a combat scene ([units](units.md)). It is a display fault: the rules are not affected.
- A telephone cut at the wrong moment damages the save ([modem](modem.md)).
