# Playing without the console

Two tools run the game's program outside a Mega Drive, without rewriting its rules:

| | `engine/` | `explorer/console.js` |
|---|---|---|
| Purpose | play whole games, very fast | show the combat scenes in the page |
| Method | 68000 translated to C, instruction by instruction | 68000 interpreted in JavaScript |
| Screen | none | complete video processor for what the game uses |
| Frame wait (`$5AC6`) | returns at once | one displayed frame |

## Where to start

There are two headless engines. They play the same games, move for move ([the proof](ruleset.md)).

| | `cartridge` | `rules` |
|---|---|---|
| What it is | the game's program, translated to C | the rules and the AI rewritten in Python (`rules/`) |
| Speed | 0.01 to 0.4 s per game day | about 0.1 s on a small map, 4 to 5 s on the Urals |
| Can be modified | no | yes |
| Bug fixes | no | yes, one by one ([list](bugs.md)) |
| Use it for | statistics, a reference | understanding, changing a rule, preparing a remake |

A single command for both:

```
python3 tools/play.py ROM --trial small                                    # trial map: small, large or islands
python3 tools/play.py ROM --scenario 36 --days 5                           # a scenario of the game, 0 to 42
python3 tools/play.py ROM --map examples/two-bridges.json --games 20       # your own map (docs/maps.md)
python3 tools/play.py ROM --trial large --engine rules --fixes all
python3 tools/play.py ROM --scenario 0 --json game.json                    # all the detail in a file
```

| Option | Effect |
|---|---|
| `--seed N` | start of the randomness; same seed, same game. The following games take N+1, N+2… |
| `--games N` | number of games |
| `--days N` | stop after N days |
| `--engine` | `cartridge` (default) or `rules` |
| `--fixes` | `all`, or names separated by commas; with `rules` only |
| `--json F` | summary of each day, and list of the units at the end |

The JSON file contains one entry per game: `seed`, `finished`, `engine`, `corrections`, `by_day` and `end` (date, days left, and for each side: funds, units, vehicles, worth, towns), `units` (side, model, position, vehicles, fuel, ammunition, experience).

From a program:

```python
import sys; sys.path.insert(0, 'tools')
import play                                                # adds engine/ and rules/ to the path
e = play.Match(ROM)                                        # only one per process
finished, ram = play.play(e, 36, None, seed=1, days=3, engine='rules', follow=print)
print(play.summary(e.rom, ram)['sides'])
```

All sides are played by the computer. The rest of this page describes the first engine; [ruleset.md](ruleset.md) describes the second.

## 1. The idea

A game of the computer against itself takes minutes on the console: 1,148 seconds for a single day of the Urals. Impossible to draw statistics from it, or to verify a rule over thousands of cases.

Three ways were possible.

| Way | Advantage | Drawback |
|---|---|---|
| Accelerated emulator | faithful by construction | also simulates the screen, the sound and the clock |
| Rewriting by hand | readable, modifiable | each misread rule becomes an invisible error |
| **Automatic translation** | fast, and faithful without having to understand | the code produced is unreadable |

The engine follows the third. It contains no rule of the game: it runs those of the cartridge. It therefore serves as the **referee** for the rewriting in `rules/`, by playing the same game as it.

It is neither a Mega Drive emulator nor a recovered source code.

```mermaid
flowchart LR
  ROM[User's cartridge] --> D[tests/test_code.js<br>disassembles]
  D --> T[engine/translate.py<br>68000 to C]
  H[core.h, run.h<br>memory, flags, dispatch] --> T
  T --> C[build/engine.c<br>never committed]
  C -->|gcc| S[build/engine.so]
  S --> E[engine/engine.py<br>load, run, call]
  E --> P[engine/match.py<br>whole games]
  E --> V[tests/test_engine.py<br>comparison]
  G[engine/reference.py<br>real game in the emulator] --> V
```

## 2. Running it

You need Python 3, Node.js, gcc and your own cartridge (checksums in [cartridge.md](cartridge.md)). The emulator is only needed for the comparison tests.

```
python3 engine/match.py ROM --basic --games 200    # small 14 × 10 map, two sides
python3 engine/match.py ROM --basic --show         # the map as text, every five days
python3 engine/match.py ROM --scenario 36          # the Urals
```

The first run translates and compiles, in about 25 seconds. The following ones reuse `build/engine.so`, rebuilt as soon as the cartridge or the translator changes.

`build/engine.c` and `build/engine.so` derive from the ROM. They stay outside the repository and **must not be redistributed**.

## 3. How the translation works

### One instruction, one line of C

Registers `D0`-`D7` and `A0`-`A7` become local variables, and so do the flags X, N, Z, V and C. `r` is the current result, `e` and `f` the addresses of the operands. Here is what the translator produces for four instructions written for the example:

| 68000 | C produced |
|---|---|
| `add.w D1, D0` | `{uint32_t s,d;s=(D1&65535u);d=(D0&65535u);ADD(s,d,65535u,15);x=c;D0=(D0&~65535u)\|((r)&65535u);}` |
| `move.b ($4,A0), D2` | `{e=(A0+0x4u);r=rd8(e);D2=(D2&~255u)\|((r)&255u);n=r>>7&1;z=!r;v=c=0;}` |
| `beq $100` | `if(z)goto L100;` |
| `rts` | `pc=rd32(A7);A7+=4;goto dispatch;` |

An 8- or 16-bit write keeps the upper part of a data register, as the real processor does. Flags are always computed; gcc removes those nobody reads.

### Direct jumps and computed jumps

The whole program fits in a single C function, `eng_run`, where each instruction carries a label. A jump whose target is written in the code is a plain `goto`.

The others (`rts`, `jmp` and `jsr` through a register or a table) go through `dispatch`. It reads `pc`, looks up its number in table `IX`, then jumps. `IX` lists:

- the targets of direct jumps;
- the return points of calls;
- the entry points named in `explorer/code.js`;
- **every instruction that follows a return or an unconditional jump**.

The last rule comes from a failure. The game sometimes jumps through tables whose targets appear nowhere as such. Yet such a block almost always begins just after the end of another.

A jump to an address missing from `IX` leads to `lost`: the engine stops and gives the address. It never guesses.

### The scope

Addresses `$4FC0` to `$23000` are translated, that is 26,753 instructions and 6,335 entry points. Eight jumps leave this zone; none was taken in the games played. The translator refuses to produce a file if it meets an instruction it does not know.

### The memory

| Addresses | Content | Engine |
|---|---|---|
| `$000000`-`$0FFFFF` | cartridge | read |
| `$200000`-`$20FFFF` | save | read and written |
| `$E00000`-`$FFFFFF` | 64 KB of work RAM, repeated | read and written |
| the rest | screen, sound, pads | reading: 0; writing: ignored |

### The only departure from the program

`$5AC6` waits for the next frame. Without a screen interrupt, it would wait forever. It is replaced by an immediate return, and it is the **only** routine modified.

A consequence to be aware of: on the console, the interrupt also draws a random number at every frame (`$5222`). The engine does not. A game of the engine is therefore a game the original **could** play, not the one a console would play from the same instant. In return, it is reproducible: same start and same seed, same game to the byte.

## 4. Using it from Python

Examples to run from the root of the repository.

Playing a game while reading the memory between two sides:

```python
import sys; sys.path.insert(0, 'engine')
from match import Match
import basic
e = Match(ROM)
pc = e.begin(0, basic.lay, seed=1)          # scenario 0, replaced by the small map
while pc != 0xB730:                         # game over
    pc = e.step(pc)                         # plays one side
print(e.army(), 'days left', e.ram[0xCC18])
```

Querying a single routine, here the distance between two cells (`$F53A`):

```python
e.call(0xF53A, dict(d1=20, d2=20, d3=25, d4=22))      # x, y, then x, y
print(e.r[1] & 255)                                    # the result is in D1
```

It is the simplest way to verify a rule: set up the situation in `e.ram`, call, read. The useful addresses are in [architecture.md](architecture.md) and [routines.md](routines.md).

To stop at any address, for instance to watch the computer decide: pass the addresses as `entries` and `halts` to `translate.main`. The engine stops there at each passage, and carries on if it is run again from there. `tests/test_passes.py` uses this.

Slipping C in front of an instruction, for example to count the random draws of a game:

```python
import translate
so = translate.main(ROM, 'count', {0x5AF4: 'wr32(0xfffffff8u,rd32(0xfffffff8u)+1);'})
e = Match(ROM, so)
pc = e.begin(0, basic.lay, seed=1)
while pc != 0xB730: pc = e.step(pc)
print(int.from_bytes(bytes(e.ram[0xFFF8:0xFFFC]), 'big'), 'draws')
```

| Function | Role |
|---|---|
| `load(ram, regs)` | sets 64 KB of memory and 16 registers |
| `run(pc, stops, budget)` | runs until one of the addresses of `STOPS` |
| `call(routine, regs, budget)` | calls a routine and waits for its return |
| `Match.begin(scenario, setup, seed, human)` | prepares a game through the game's own routines |
| `Match.step(pc)` | plays one side |

Good to know before using it:

- **Only one engine per process.** The memory belongs to the C library: two `Engine` objects of the same library would share it. To play in parallel, start several processes.
- The stops of `run` are compiled: those of `STOPS`, in `translate.py`, plus those passed as `halts`.
- `budget` counts the passages through `dispatch`, not the instructions. It protects against loops that make some; a closed loop made of direct jumps never returns.
- The registers are in `e.r`: 0 to 7 for `D`, 8 to 15 for `A`.

## 5. The files

| File | Role |
|---|---|
| `translate.py` | `Op` translates an operand, `Tr.one` an instruction, `main` assembles and compiles |
| `core.h` | memory, additions, shifts and their flags |
| `run.h` | the function `eng_run`: registers, `dispatch`, exits |
| `engine.py` | the library as seen from Python |
| `match.py` | start of a game, progress, statistics |
| `basic.py` | the trial maps |
| `gamemap.py` | reading a map of the cartridge, placing your own ([maps.md](maps.md)) |
| `measure.py` | measuring the computer over thousands of games ([character.md](character.md)) |
| `reference.py` | the real game in the emulator, for comparison |

## 6. The proof

`tests/test_engine.py` plays the same game in the emulator and in the engine, then compares at each turn the 16 registers and all the memory except the stack (above `$FFFD00`). In the emulator, the frame wait and the interrupt are neutralised: without that, randomness would depend on time.

| Game | Side turns | Mismatches | Console | Engine |
|---|---|---|---|---|
| Small map, to the end | 50 | 0 | 708 s | 0.24 s |
| Poland, to the end | 20 | 0 | 262 s | 0.09 s |
| Urals, first day | 5 | 0 | 1,148 s | 0.31 s |

The engine is about 3,000 times faster.

**What this does not prove.** Zero mismatches holds for the code these games went through. A routine they do not call is translated by the same rules, but has not been compared. To extend the proof, add a `compare(...)` line to `tests/test_engine.py` with another scenario.

## 7. The computer against itself

| Map | Games | Result | Time per game day |
|---|---|---|---|
| Small map | 200 | 191 run to the end of the time limit, 9 eliminations of the second side | n/a |
| Poland | 200 | 149 run to the end of the time limit, Germany is eliminated 45 times, Poland 6 | 9 ms |
| Urals | 4 | Germany is eliminated every time, on days 14, 15, 22 and 23 | 307 ms |

The German AI therefore plays its part badly: the game is tuned for a human on that side. Four games of the Urals do not make a statistic.

## 8. Limits

- The C produced is not made to be read, nor to have a rule changed in it.
- The campaign is not chained: each game is an isolated scenario.
- No human player: all sides are played by the computer.
- Movement animations wait for a signal from the screen: playing them "shown" would block the engine. `match.py` keeps them hidden.
- Only one version of the cartridge has been studied. The addresses are valid only for it.

## 9. Applying it to another game

The method is not specific to this game; the addresses are. In order:

1. **Disassemble by following the program**, not byte by byte: data taken for code would give absurd C.
2. **Check that no code runs in work RAM** and that none modifies itself. This translation freezes the program.
3. **Find the frame wait** and neutralise it. It is what separates the logic from the display.
4. **Translate, run, and follow the stops on `lost`**: each one reveals a forgotten jump target.
5. **Build the reference**: the same game, with the same neutralisation, in an emulator.
6. **Compare all the memory at fixed points**, not only the result. A mismatch then shows at the turn where it is born.

A game whose logic depends on real time, on the pad at every frame or on screen collisions is ill suited. A turn-based game is the ideal case. The translator also lacks the instructions this game does not use (`abcd`, `sbcd`, `movep`, `tas`, `addx`, `subx`, `chk`).

## 10. The scenes in the page

The Combat tab prepares in memory two units, two cells and the weather, then calls `$D73C`, the game's entry for a fight, or `$AE84` and `$AEB8` for a bombing. The sounds requested in `$A01C0A` go to the driver of the Sound tab.

The picture is drawn at the end of each period, when the program is waiting for the next one. Drawing it just after the interrupt would be wrong: the game still writes its figures and its backdrop columns at the start of the frame.

### The proof

- `tests/test_console.py`: a side's turn played by this processor and by the engine gives the same memory. Small map, Poland and scenario 14, that is 270 million instructions, 0 mismatches.
- `tests/test_display.py`: 67 scenes, 60 of them drawn at random, compared dot by dot with the emulator. All results identical; **28,267 frames out of 28,274** are too. The other 7 come from two scenes in snow and storm; cause not investigated.

The test removes the random draw the game makes at every frame (`$5222`). Otherwise the scatter of the projectiles would depend on the loading time of the real console.

### Limits

- The slowdowns of the console and the loading time are not reproduced.
- For indirect fire, the salvo is assumed to arrive on the right cell.
- A single unit cannot be shown: the Me 163C, which [also freezes the real console](units.md).
