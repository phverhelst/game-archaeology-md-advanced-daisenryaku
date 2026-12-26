# How a map is made

From the cartridge to the game, then the other way round: making your own and playing it. The corresponding code is short: `engine/gamemap.py`.

## In brief

- A map is a grid of **64 × 64 bytes**, always. One byte per hexagon: its **cell type**, from 0 to 68.
- The type says everything the rules and the drawing need to know, through tables. The map contains no picture, no unit and no durability.
- A smaller map is the same grid, with edges out of play.
- A scenario brings together **three pieces stored apart**: the record, the map, the list of the units.

```mermaid
flowchart LR
  F["Scenario record<br>$7EF28, 112 bytes"] -->|"byte $08: number n"| T1["Table of the maps $6F9D0<br>4 bytes per number"]
  F -->|"same number n"| T2["Table of the units $8026C"]
  T1 --> L["Compressed block"] -->|"LZSS $7B98"| G["4,096 bytes<br>$FFA000"]
  T2 --> U["3 bytes per unit"] --> E["24 bytes per unit<br>$FFB000"]
  F -->|"bounds $0F-$12"| B["bit 7 set outside the bounds"] --> G
```

## The grid

The address of a cell is `Y × 64 + X`. Odd rows are shifted by half a cell to the right. The six neighbours are obtained by an addition:

| Row | Neighbours |
|---|---|
| even | −65, −64, −1, +1, +63, +64 |
| odd | −64, −63, −1, +1, +64, +65 |

On loading (`$6672`), the game marks what lies outside the bounds: bit 7 set on the columns, byte `$A2` on the rows (sea out of play). The right and bottom bounds are excluded: "1 to 63" means 1 to 62.

## The cell types

The side is added to the first number of a series: the town of side 3 is 9 + 3 = 12. Sides go from 0 to 7: B1, B2, R1, R2, G1, G2, Y1, Y2.

| Type | Name in the game | Protection % |
|---|---|---|
| 0 | 中立地帯 (*chūritsu chitai*), neutral zone | 0 |
| 1 | 平地 (*heichi*), plain; quagmire, snow field | 5; 0; 5 |
| 2 | 森 (*mori*), forest | 30 |
| 3 | 道路 (*dōro*), road; disappears under snow | 0; 5 |
| 4 | 荒地 (*arechi*), rough terrain | 20 |
| 5 | 砂漠 (*sabaku*), desert | 5 |
| 6 | 山 (*yama*), mountain | 50 |
| 7 | 川 (*kawa*), river | 0 |
| 8, 9-16 | 都市 (*toshi*), neutral town, then those of the sides | 40 |
| 17, 18-25 | 空港 (*kūkō*), airfield | 10 |
| 26-33 | 首都 (*shuto*), capital; never neutral | 50 |
| 34 | 海 (*umi*), sea | 0 |
| 35, 36-43 | 港 (*minato*), port | 20 |
| 44, 45 | 橋 (*hashi*), bridge over a river, over the sea | 0 |
| 46 | 要塞 (*yōsai*), fortification | 50 |
| 47 | 湿地帯 (*shitchitai*), marsh | 0 |
| 48 | destroyed road | 5 |
| 49, 50 | destroyed bridge, over a river, over the sea | 0 |
| 51, 52, 53 | ruin of a town, of an airfield, of a port | 45, 15, 25 |
| 54, 55 | 鉄道 (*tetsudō*), European railway, Russian railway | 0 |
| 56 | destroyed railway | 0 |
| 57, 58 | European railway bridge, over a river, over the sea | 0 |
| 59, 60 | Russian railway bridge, over a river, over the sea | 0 |
| 61, 62 | destroyed railway bridge | 0 |
| 63 | カッタラ凹地 (*Kattara ōchi*), Qattara Depression | 25 |
| 64 | ボカージュ (*bokāju*), bocage | 20 |
| 65 | 浅瀬 (*asase*), shoal | 5 |
| 66, 67 | アウトバーン (*autobān*), motorway, then destroyed | 0, 5 |
| 68 | ruin of a capital | 45 |

The names are in katakana in the cartridge; the kanji are our reading. Beyond 68, the tables no longer make sense.

## The tables that give the byte a meaning

| Table | Entry | Gives |
|---|---|---|
| `$2AB3A` | type × 12 + ground × 2 | cost row, then terrain, according to the ground: 0 normal, 1-2 mud, 3-5 snow and frost |
| `$238FA` | movement mode × 60 + cost row | points to enter, 255 if forbidden |
| `$2B18E` | terrain | protection |
| `$2AE76` | terrain × 8 | name, 8 characters |
| `$19B7C` | type | nature in 4 bits, owner in 4 bits (8: nobody): `$8` town, `$9` airfield, `$A` capital, `$B` port, `$C` bridge, `$D` destroyed bridge, `$F` ruin |
| `$1322C` | ground × 70 + type | drawing: number of a fixed picture, or bit 7 and the number of a family of 64 pictures depending on the six neighbours |
| `$130FC` | type × 4 | what the cell connects to (road with road, coast with sea…) |
| `$38332`, `$4342A` | 12 bytes per picture | the six 8 × 8 tiles of a 24 × 16 cell |

**Taking a town, laying a bridge, razing a port: it always means changing one byte.** Durability is kept apart, in `$FFC900`: one byte per structure (any type whose nature is not 0), in the reading order of the map. Hence a constraint: 256 structures at most.

## The compression

A classic LZSS, with a 4 KB window (`$7B98`). Maps go from 4,096 bytes to 1,417 on average, between 577 and 2,118.

1. A 16-bit word: number of compressed bytes that follow, minus one.
2. A byte of flags, read from bit 7 to bit 0, for eight items.
3. Bit at 1: one byte copied as is. Bit at 0: a word, whose high 12 bits give a position in the window and low 4 bits a length, minus 3.
4. The window starts filled with zeros, and writing starts at `$FEE`.

The same routine serves for the long texts.

## The units and the sides

A starting unit fits in three bytes: `Y`, then `XXXXXXMM MMMMMMMM` (X in 6 bits, model in 10). One list per side present, in the order of the sides, closed by a byte above `$7F`. The game fills in the rest: full strength, fuel and ammunition.

The scenario record is detailed in [scenarios.md](scenarios.md). Two traps:

- The 256 unit slots are shared out in slices, according to each side's maximum, **even if it is absent**. Their sum must not exceed 256.
- The **headquarters** (`+4`, `+5` of a side) is distinct from the "capital" cell. Eight sides of the game have their headquarters on an ordinary town.

## Making and playing your own map

```
python3 tools/maps.py extract ROM 36                         # the Urals, into build/map-36.json
python3 tools/maps.py check ROM examples/two-bridges.json
python3 tools/play.py ROM --map examples/two-bridges.json --games 5
```

`examples/two-bridges.json` is a small hand-made map, to copy and modify. Fields of the file:

| Field | Meaning |
|---|---|
| `base` | host scenario: it supplies what the file does not say (conditions of the models to develop) |
| `bounds` | `[x0, y0, x1, y1]`, x1 and y1 excluded |
| `cells` | the types, row by row: either exactly the size of the bounds, or 64 × 64 |
| `date`, `days`, `decisive_limit`, `climate` | two-digit year, month, day; duration; limit of the decisive victory; 0 West, 1 South, 2 desert, 3 East, 4 Norway |
| `allowed_kinds` | six bytes, one bit per kind of unit; 255 everywhere: everything is allowed |
| `sides` | `side` (0 to 7), `team` (`computer`), `nation`, `slots`, `capital` `[x, y]`, `funds`, `allies`, `units` (`model`, `x`, `y`) |

Model and nation numbers can be read in the explorer, Units tab. The date decides which models can be bought.

**An extracted map remains material of the game: it has no place in the repository.** `extract` writes to `build/`, which is excluded from it.

A map can also be made on the console, with the [hidden editor](editor.md). Putting a map back *into* the cartridge would require a compressor, which is not written.

## What about Super Daisenryaku?

*Super Daisenryaku* (Mega Drive, 1989) is Sega's previous game in the series. The hypothesis of an identical organisation is Philippe Verhelst's. **It is not verified: its cartridge has not been studied.**

| Clue | For or against |
|---|---|
| Its manual announces maps of 64 × 64 hexagons, and up to four players | for: same grid; but four sides instead of eight |
| Same publisher, and the byte grid suits the 68000 | for, weakly |
| 4 Mbit cartridge instead of 8, two years earlier | neutral: compression is likely, but not necessarily the same |
| Neither European and Russian railways, nor 1939-1945 weather to provide for: modern warfare | against an identical table of types |

The most likely is therefore the same grid, with other type numbers. To settle it:

1. `python3 tools/maps.py find SUPER.bin` looks for any address table leading to blocks of this LZSS that are exactly 4,096 bytes long. On *Advanced Daisenryaku*, it finds the table at the first attempt.
2. If it finds one, display a map and compare the numbers: sea and plain will be the most frequent.
3. If it finds nothing, look in RAM, in an emulator, for a zone of 4,096 bytes that changes when a town is taken. The routine that fills it will give the compression.

A detail that links the two studies: this game contains maps taken from *Phantasy Star*.

Sources: [manual](https://archive.org/download/SEGAGenesisMegaDriveManuals/Super%20Daisenryaku%20%28Japan%29%20%28Rev%20A%29.pdf), [StrategyWiki](https://www.strategywiki.org/wiki/Super_Daisenryaku), [arcade-history](https://www.arcade-history.com/game/56915/).

## Verification

- `python3 tests/test_gamemap.py ROM`: the 44 maps, read then put back by `engine/gamemap.py`, give the same memory as the game's own loading, byte for byte.
- `node tests/test_maps.js ROM build/maps.json`: maps, units and 4,752 drawn cells, compared with the game's screen.
