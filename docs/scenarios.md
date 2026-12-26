# Scenarios, maps and campaign

## The record of a scenario: 112 bytes from `$7EF28`

44 records, read by `$6488` and `$650E`. The record placed just before (`$7EEB8`) serves the map editor.

| Bytes | Content |
|---|---|
| `$00-$07` | name |
| `$08` | number of the map and of the unit list (different from the scenario number) |
| `$09-$0B` | starting date: year, month, day |
| `$0C` | number of turns; a turn is worth one day |
| `$0D` | limit of the decisive victory, in turns |
| `$0E` | climate: 0 Western Europe, 1 South, 2 desert, 3 East, 4 Norway (names chosen by us) |
| `$0F-$12` | bounds of the map: left, right, top, bottom |
| `$13-$18` | three pairs "text, next scenario" |
| `$19` | conditions met, required by some models to develop |
| `$1A-$1F` | allowed unit types, one bit per type |
| `$20-$6F` | eight sides of 10 bytes |

A side: army (name in `$233F1`, 9 bytes each), nation, maximum number of units, team (0 absent, 1 player, 2 opponent), X and Y of the capital, funds (2 bytes), two bytes of settings. Sides go in pairs of the same colour: blue, red, green, yellow.

## The map

The complete format, and how to make your own: [maps.md](maps.md). The essentials:

Always 64 × 64 bytes, compressed in LZSS (4 KB window, routine `$7B98`), address in table `$6F9D0`. Each byte is a cell type; bit 7 puts it out of play. Odd rows are shifted by half a cell to the right.

`$2AB3A` gives for each type 6 pairs "category, terrain", one per state of the ground: 0 normal, 1-2 mud, 3-5 snow. The plain becomes a quagmire then a snow field, and the river freezes.

Drawing (`$12EDA`): a cell measures 24 × 16 dots, that is 6 tiles. Roads, rivers, forests and coasts choose their picture among 64 according to the six neighbours (`$4342A`), the others have a fixed picture (`$38332`). Bridges and ports add a second plane. Sea and rivers are animated.

## The units at the start

Table `$8026C`, then one list per side present, ended by a byte above `$7F`. Three bytes per unit: Y, then X in 6 bits and record number in 10 bits.

## Fallback capitals: verified

A side can own several towns of the capital type (シュト, terrain `$A0` + side in `$19B7C`). Its headquarters is in `+$C` of its record.

- **Headquarters taken** (`$B3FA`): if the side has a capital left, it settles in the nearest (`$B56A`). Otherwise it is eliminated (`$B616`): its units disappear, its towns go to the victor.
- **Headquarters surrounded** (`$899A`): at the start of its turn, with n enemy units less than 5 cells away, it moves out with a probability of (n − 5) × 10%, if it has somewhere to go. The rule also applies to the player.

In Normandy (37), the American and British headquarters are ordinary towns: taking them only moves the headquarters, taking their only capital eliminates the side. Six other sides (scenarios 17, 18, 26, 28, 35, 42) have no capital in their name; this case has not been tried.

The Urals (36) have nine enemy capitals for four sides. The explorer lists them for each scenario.

```
python3 tests/test_capital.py ROM 3000
```

## The tree of the campaign

A side disappears when its **last** capital falls (see above). When only sides allied with each other remain (`$B80A`), the battle is won (`$B6CA`); so **all** the enemy capitals must be taken:

1. decisive limit not elapsed: **decisive victory**, first pair;
2. otherwise **victory**, second pair.

When the last turn has passed (`$8D64`): third pair. Early in the war it leads back to the same scenario; later it moves the campaign forward. Losing all one's capitals stops the game (`$B6B8`).

The campaign begins at scenario 0. Reaching no. 43 ("Island Cp") does not start a battle: it is the normal ending (`$151E` with D0 = 1).

### The hidden ending

`$CC39` counts the decisive victories of three scenarios: 11 (England), 21 (Caucasus) and 32 (French Africa). The third ends the campaign with the other ending (`$151E` with D0 = 0). A decisive victory in scenario 31 (Turkey) leads straight to it.

The shortest routes:

- through Turkey, 9 scenarios: 0, 2, 4, 6, 8, 25, 27, 28, 31;
- through the three victories, 12 scenarios: 0, 2, 4, 6, 7, 9, 10, 11, 14, 17, 21, 32.

The normal ending takes at least 13 scenarios: 0, 2, 4, 6, 8, 25, 26, 29, 32, 33, 37, 39, 42.

### The two ending screens (`$151E`)

Watched in the emulator. Same staging: a framed photograph slides across the screen, darkens, then a text is written letter by letter. Start moves on.

| | Normal ending (D0 = 1) | Hidden ending (D0 = 0) |
|---|---|---|
| Photograph | Soviet flag above Berlin in ruins | prisoners of a concentration camp |
| Tiles, assembly | `$E5EA2`, `$E6B44` | `$E6BC4`, `$E7890` |
| Texts | `$EFC70`, 27 lines | `$EFE89`, 8 lines |
| Content | ten dates, from the Potsdam Declaration (July 1945) to the birth of the GDR (October 1949), then a quotation signed W. S. Churchill on the partition of Germany | Germany has won in Europe, but such an empire could not last a thousand years; what will remain for a thousand years are the Nazi crimes |

The hidden ending rewards the best victories with a condemnation: it is the only scene where the game explicitly judges the side it has you play. The Churchill quotation has not been found in a source; it would have to be looked for in his war memoirs.

### The credits (`$1972`)

They follow both endings: portrait of a woman (`$D3C04`), music `$82`, 18 cards. The lines come in from the sides, one four-byte record per letter (X, Y, direction). Texts through table `$EDD86`, positions through `$EE0B6`. Start returns to the beginning of the program.

Most of the names are pseudonyms. Two cards tell us something about the game:

- **Music**: the credits give the titles and the authors ([sound.md](sound.md)).
- **Thanks**: the magazines 戦車マガジン (*Sensha Magajin*, tanks) and 航空情報 (*Kōkū Jōhō*, aviation), probably the source of the unit records.

The person in charge of the modem signs "Sensou Hantai": 戦争反対, "no to war".

## What becomes of the army from one scenario to the next (`$6488`, `$6832`)

Verified by making the game carry out the change (`tests/test_capture_transition.py`).

- The units the map provides for the player are only given in the first scenario and in Standard mode; afterwards their list is skipped (`$6820`).
- Each surviving unit keeps its model and its experience, moves to the reserve (Y = `$FE`), and receives free fuel, ammunition and replacements, once per day elapsed between the two dates.
- The funds are reset to one day of income from the towns held at the end, to which those of the new scenario are added.
- The new models whose date has passed become available (`$9868`), except the German ones, which must be [developed](economy.md).
- Units are deployed and produced less than 6 cells from one's capital, on one's towns, airfields and ports, or on the cells that touch the capital (`$101A8`).

The map admits between 8 and 64 units. No sequence of the campaign lowers this maximum.

## Verification

```
python3 tests/reference_maps.py ROM
node tests/test_maps.js ROM build/maps.json
python3 tests/test_endings.py ROM
```

`test_endings.py` plays the two endings: the two photographs and the portrait of the explorer are identical to the game's screen, dot by dot, and the 18 cards to the ROM, letter by letter.

Compared with the game's memory, scenario by scenario: 44 maps, 7,154 units, 4,752 drawn cells, and 131 outcomes out of 132; the last one is the decisive victory in Turkey, which has no sequel. The cells were compared at the start of each scenario, hence with normal ground; the drawings of mud and snow follow the same table but have not been compared.
