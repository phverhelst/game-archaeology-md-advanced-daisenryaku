# The rules and the computer, rewritten

`rules/` contains everything needed to play a game between computers without running the game's program: 2,000 lines of Python, made to be read and reused in a remake. The tables (units, weapons, terrains) are read in the user's cartridge; none is copied.

```
python3 tests/test_game.py ROM all 1 6          # the 43 scenarios, six days, compared with the cartridge
python3 tests/test_game.py ROM large 20         # twenty whole games on a trial map
```

## What is proven

The cartridge (`engine/`) and the rewriting play the same game side by side. At the end of each side's turn, the comparison covers the map, the 256 units, the eight sides, the durabilities, the date, the weather, the available models and **the seed of the randomness**. A single draw too many or too few and everything diverges: a game identical to the end means that each decision was taken for the same reasons, in the same order.

| Series | Games | Side turns | Mismatches |
|---|---|---|---|
| The 43 scenarios, ten days, seed 2100 | 43 | 1,870 | 0 |
| The 43 scenarios, ten days, seed 5000 | 43 | 1,914 | 0 |
| Trial maps, whole games | 80 | 4,120 | 0 |

Earlier series had revealed about fifteen rare mismatches, all explained and then reproduced. The last series found none; rarer ones may remain.

**Outside this proof**: everything that requires a player (menus, chosen retaliation, automatic march, modem), the passage from one scenario to the next, and the V-2s, which the computer never fires. These rules have their own tests, except the menus.

The tests by pieces remain useful to locate an error: `tests/test_ruleset.py` for the rules, `tests/test_ai.py` and `tests/test_passes.py` for each pass of the computer.

## The files

| File | Content |
|---|---|
| `ruleset.py` | `State`, `Unit`, `Model`, `Weapon`, `Side`; start of turn, sight, alliances, capture, merging, resupply, works, transport, strayed fire, automatic orders |
| `pathing.py` | cells within reach, zones of control, boarding |
| `combat.py` | combat, retaliation, ambush, losses aboard, bombing, atomic bomb |
| `day.py` | income, date, weather, new models, evolutions |
| `computer.py` | attack, capture, unloading, long-range fire, withdrawal, resupply, purchases |
| `passes.py` | the other passes: removal, garrison, loadout, engineers, bombing, suppliers, reconnaissance, boarding, transports, merging, invasion, trains |
| `game.py` | `Game`: the sequence of the turns; `Turn`: the thirty passes and the walk towards a distant goal |
| `bugs.py` | the flaws of the game, each of which can be fixed separately |

```python
from game import Game, ALL_FIXES
p = Game(rom, ram)                         # the original, flaws included
p = Game(rom, ram, corrections=ALL_FIXES)  # the corrected version
while p.play_side(): pass
```

`ram` is the game's memory (64 KB) at the start of a side's turn. `engine/match.py` prepares one for any scenario. The state stays at the game's own addresses: that is what allows the byte-by-byte comparison.

## Two versions

**The original** is the default mode. **The corrected version** applies the fixes of `bugs.py`, all or a selection. A dictionary per side lets you oppose them: `{0: ALL_FIXES, 2: ()}`. The list is in [bugs.md](bugs.md).

A fix only changes what the program manifestly intended to do. Debatable but deliberate choices (artillery firing by guesswork, one unit out of two preferring distant towns) remain in both versions.

### Does the corrected version play better?

Not really. The two were opposed on the symmetric maps, 60 games each, half on each side. Share of the corrected side at the end, 95% margins:

| Map | Army | Towns |
|---|---|---|
| small | 53.4% ± 2.5 | 51.2% ± 3.1 |
| large | 49.3% ± 3.0 | 49.1% ± 1.5 |
| islands | **43.4%** ± 2.0 | **47.1%** ± 0.8 |

On the islands, it even plays worse. `full` and `shelter`, tried alone, have nothing to do with it (50.0% and 50.7% ± 1.5); the cause remains to be found. Fixing a program is not balancing it: its thresholds may have been tuned by trial with their errors in place. (Measurement made just before `speed_read` was added.)

## What is missing for a remake

- **The player.** Their orders go through the same rules, but the menus and the manual retaliation screen are not included.
- **The campaign**: moving from one scenario to the next with one's army ([evolution](evolution.md), [economy](economy.md), [scenarios](scenarios.md)).
- **A clean state.** Here everything lives in 64 KB of memory. A remake will keep its units in real objects; it can check itself against this version, which is more readable than the cartridge.
- **Speed.** A computer turn takes from 0.1 to 2 seconds in Python. The same logic in a compiled language would be instantaneous.
