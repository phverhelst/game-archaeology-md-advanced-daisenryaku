# Units and weapons

## The alphabet

The game uses neither ASCII nor Shift-JIS: `$00-$09` digits, `$0A-$13` Roman numerals I to X, `$14` space, `$15` A, `$2F` a, `$49` ア, `$9B` full stop, `$A5` mm, `$A6` kg. The complete table is in `explorer/rom.js`.

## A unit: 34 bytes from `$2B1F2`

| Bytes | Content | Proof |
|---|---|---|
| `$00-$07` | name | screen |
| `$08` | speed (速度) | screen |
| `$09` | defence against air (空防御) | screen |
| `$0A` | defence against ground (地防御) | screen |
| `$0B` | **unknown** (100 for ships, trains and fixed works, 1 for infantry) | |
| `$0C` | fuel (燃料) | screen |
| `$0D` | movement mode, names in `$2376A` | screen |
| `$0E-$0F` | cost per vehicle | code (`$227C6`) |
| `$10-$11` | transport capacities, 3 bits each | code (`$CE44`) |
| `$12` | high 4 bits: spotting; low 4 bits: strength | screen |
| `$13` | low 5 bits: price of the fuel; high 3 bits: replacements per resupply | code (`$E40E`, `$E4C0`) |
| `$14-$15` | picture | code (`$F3E8`) |
| `$16` | type, names in `$237C6` | screen |
| `$17` | low 4 bits: class (0 plane, 1 armour, 2 infantry, 3 ship, 4 submarine) | code (`$DEA8`) |
| `$18` | base, resupply, category when carried | see [skills.md](skills.md) |
| `$19` | skills | see [skills.md](skills.md) |
| `$1A-$21` | four weapons | screen |

"Screen": the number was compared with the one the game prints on its 性能 sheet, for all units.

## Nationality

It is not in the record, but in the table of the models (`$280EC`, 12 bytes per unit, byte 6). On the map, it no longer serves: a unit belongs to the side written in its byte `$0F`, set by the scenario's list or by whoever produced it.

Nationality only decides what a side can **develop and produce** (`$9418`, `$989A`). Each side has a nation (byte `$0F` of its 32 bytes). Table `$99AA` gives, for each model nationality, a mask of the nations entitled to it.

| Code | Nation | Models |
|---|---|---|
| 0 | Germany | 197 |
| 1 | United Kingdom | 145 |
| 2 | USSR | 97 |
| 3 | United States | 104 |
| 4, 5, 6 | France, Italy, Poland | 34, 41, 6 |
| 9 to 11 | Netherlands, Belgium, Yugoslavia | 3, 6, 4 |
| 13 to 15 | Finland, Hungary, Romania | 7, 11, 6 |
| 16 to 18 | partisans, British paratroopers, American paratroopers | 1, 3, 1 |
| 19 | common to all | 16 |
| 20 | trains, all except the USSR, which has its own | 1 |
| 21, 22 | artillery and infantry of the small nations | 4, 3 |

Codes 7 (Denmark, Iraq, Iran, Turkey), 8 (Norway) and 12 (Greece) have no model of their own.

A scenario can therefore give any model to anyone: 331 starting units out of 7,154 are foreign to their side (captured equipment, lend-lease). Their side cannot produce more of them.

## A weapon: 14 bytes from `$30D96`

Number of the name, unknown, then effectiveness against planes, armour, infantry, ships, submarines, rounds per vehicle, an unknown, range (high 4 bits) and accuracy (low 4 bits), and finally four ammunition values, one per loadout (武装).

At range 0 or 1, these low 4 bits are in fact the initiative, which decides the order of fire. From range 2 on it is an accuracy, displayed multiplied by 10 (`$D01A`). Byte 7 gives the number of rounds per vehicle. See [combat.md](combat.md).

Loadouts explain a trick of the game: the Flak 88 gun has two weapons, one anti-aircraft and one anti-tank, and the same stock is split 7/3 or 3/7 depending on the loadout chosen.

## What a unit costs

- Producing: cost × strength (`$227C6`).
- Changing model: (cost of the new − half the cost of the old) × strength (`$EFB2`, `$F23C`).

Both prices are verified ([economy.md](economy.md), [evolution.md](evolution.md)). Everything about money is in [economy.md](economy.md).

## The pictures

Entry of 4 bytes in `$890F4`: group, rank in the group. The group gives the palette (10 colours, `$85800`), the tiles (`$92B74`, so-called Nemesis compression), the assembly (`$F14B0`, so-called Enigma) and the sizes (`$F0F6C`, 3 bytes per view).

## A bug: the Me 163C crashes the console

Its record asks for the second view of group `$3A`, which has only one. The game then reads the sizes of the next group, shifted by one byte, and believes the picture is 236 tiles wide and 5 high. The enlargement (`$1399E`) overflows its buffer and overwrites the memory: black screen, then noise, with no return.

Reproduced on the intact ROM, by changing in memory the number of a tank to that of the Me 163C, then opening 性能. A combat scene with this plane, on either side, freezes likewise (`$149D0`, endless loop), whereas the 689 other models are displayed.

**Can it be obtained?** It is only offered from April 1945 on, after the Me 163B and "from Arnhem on". Under these conditions, none of the 43 scenarios allows it, which would explain why the flaw went unnoticed. This is a computation on the tables, not a game played. It remains to be seen whether Rev A fixes the flaw. The 689 other sheets open.

## Verification

```
sh tools/setup.sh                                       # emulator and disassembler
python3 tests/reference.py ROM                          # 689 sheets out of 690; the mismatch is the Me 163C
node tests/test_images.js ROM build/reference.json      # 558 pictures out of 558
```
