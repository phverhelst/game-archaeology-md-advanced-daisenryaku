# The day, the weather, sight and alliances

## The change of day (`$8D5E`): verified

In order: one turn fewer, repairs of 10, date, weather, units lost to the thaw, [income](economy.md). A unit disappears with its passengers if its cell has become impassable for it and is water: a river or sea that thaws. A quagmire does not kill.

## The weather (`$8DA2`): verified

Each climate gives a number T per month (`$8F0A`). With a draw from 0 to 199, tomorrow's sky depends on today's:

| Today | T in 200 | T in 200 | 100 − T in 200 | 100 − T in 200 |
|---|---|---|---|---|
| sun | clouds | rain | sun | sun |
| clouds | rain | storm | sun | clouds |
| rain | storm | storm | sun | rain |
| storm | storm | storm | sun | sun |

| Climate | T, from January to December | Snow months |
|---|---|---|
| 0 West | 27 22 16 19 26 25 28 31 25 25 25 25 | 1-3, 11-12 |
| 1 South | 35 29 19 22 26 13 8 12 35 47 48 36 | none |
| 2 desert | 2 2 2 1 2 0 0 0 0 1 2 4 | none |
| 3 East | 16 14 17 18 26 34 37 37 29 26 18 18 | 1-4, 10-12 |
| 4 Norway | 4 3 3 2 3 13 17 15 7 6 5 3 | 1-5, 9-12 |

In the snow season, rain and storm are displayed as snow and blizzard.

**The ground has a memory.** A counter from 0 to 12 drops by 1 per day of sun, rises by 1 in rain and by 2 in a storm. Divided by 3, it gives the state of the ground: normal, then two degrees of mud, or three of snow. After a long spell of bad weather, it takes up to ten days of sun to return to normal ground.

The 天候 line of the settings stops everything: sun and normal ground.

## What can be seen (`$12776`, `$1280A`): verified

A cell is seen if it is within the radius of a unit or a town, one's own **or an ally's**.

- Unit: its spotting (high 4 bits of byte `$12`); relief does not get in the way.
- Plane: 1 cell as soon as it is not sunny.
- Types 37 to 41 (ships): 1 cell in a storm or blizzard.
- Town, airfield, port: 1 cell.

## Alliances (`$B540`, `$B80A`, `$B616`): verified

One byte per side, one bit per ally. Attacking, bombing or taking the town of an ally erases the alliance on both sides, with no way back during the game. Sight is shared, but neither money nor production bases. When only allies remain, the game is over.

An eliminated side (`$B616`) loses all its units, and its towns go to whoever took its last capital. If a bomb destroyed it, they become neutral.

## Merging (`$E88C`): verified

合流 (*gōryū*): two adjacent units of the same model, without passengers. Vehicles are moved one by one, up to the full strength. The unit that receives some takes the average, weighted by vehicles, of fuel, ammunition and experience. An emptied unit disappears. Both have played, and a plane burns at least half its speed.

**A bug**: when the computer's turn is hidden (`$CDD2`), the average is skipped. The receiving unit keeps its experience, its fuel and its ammunition, good or bad. Fog therefore slightly changes the strength of the computer.

## Leaving it to the game (`$11428`): verified

行軍 (*kōgun*) gives a unit a distant goal. 全自動 (*zenjidō*) carries out what is ticked, in this order: refills at the base, marches, captures, works. The march follows the shortest path and stops on the last free cell within reach. It ends when the goal is reached; it also believes it is over if a friendly unit, adjacent to an enemy, occupies that goal.

**A route bug** (`$1170C`): a cell held by a friendly unit adjacent to an enemy is taken for a possible step. The unit then falls back from that cell, but along the route computed for this turn, which may differ from the planned path. So it sometimes ends up to one side, about three times in a thousand in our random situations. Reproduced: 16,700 marches, no mismatch. Captures never touch an allied town; works are limited to reinforcing the town or capital occupied. The automatic refill spends the funds like the ordinary one.
