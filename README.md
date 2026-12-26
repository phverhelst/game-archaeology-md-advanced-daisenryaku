# Advanced Daisenryaku (Mega Drive, 1991): a study of the cartridge

*Advanced Daisenryaku: Deutsch Dengeki Sakusen* (アドバンスド大戦略 ドイツ電撃作戦) is a hexagonal wargame by Sega, after SystemSoft: 256 units, 4,096 cells, a branching campaign, and a computer opponent famous for thinking for minutes. This repository explains how it works, lets you explore it, and plays it without a console.

**It contains no ROM and no data extracted from the game.** The tools and the explorer read your own copy.

## The explorer

**[Open it online](https://phverhelst.github.io/game-archaeology-md-advanced-daisenryaku/explorer/)**, or open `explorer/index.html` from a copy of this repository, then choose your ROM (`.bin`, `.md`, or a `.zip` containing it). The ROM is read in the browser and sent nowhere.

You can follow the campaign tree, walk through 44 maps, look up 690 units and 879 weapon records, simulate fights and watch them played by the game's own routines, read the menus and the story with romaji and English summaries, listen to the music, see how the computer thinks, and browse 788 named routines.

| Version studied | CRC-32 | SHA-1 |
|---|---|---|
| Japan, 1 MB | `E0D5E18A` | `842430c0465d810576e75851023929fec873580d` |

A "Rev A" exists; it has not been compared.

## Playing without a console

```
python3 tools/play.py ROM --trial small                             # a whole game on a small map
python3 tools/play.py ROM --scenario 36 --days 5                    # the Urals, five days
python3 tools/play.py ROM --map examples/two-bridges.json           # a map of your own
python3 tools/play.py ROM --trial large --engine rules --fixes all  # with the game's bugs fixed
```

You need Python 3, Node.js and gcc. Two engines play the same games, move for move:

- `engine/` translates the game's program from 68000 to C. It is about 3,000 times faster than the console, and serves as the reference.
- `rules/` is the rules and the computer opponent rewritten in readable Python. It reproduces the original bugs, or fixes them one by one.

The computer plays all sides. The human player, the menus and the chained campaign are not included. [The guide](docs/engine.md) explains the options, the use from Python, and how to apply the method to another game.

## The studies

Start with the [architecture](docs/architecture.md).

| Subject | What it covers |
|---|---|
| [Architecture](docs/architecture.md) | how the program works, where the time goes, how the data is stored |
| [Mechanics](docs/mechanics.md) | index of all the rules, with their degree of certainty |
| [Rules and computer, rewritten](docs/ruleset.md) | what is proven; read it before a remake |
| [Bugs](docs/bugs.md) | 32 flaws of the game that can be fixed, and a few that are only described |
| [Computer opponent](docs/computer.md) | how it decides, pass by pass |
| [Character of the computer](docs/character.md) | what each habit is worth, measured over thousands of games |
| [Headless engines](docs/engine.md) | user guide, principle and proof |
| [Maps](docs/maps.md) | format, and how to make your own |
| [Scenarios and campaign](docs/scenarios.md) | branches, hidden ending, what the army keeps |
| [Movement](docs/movement.md), [combat](docs/combat.md), [bombing](docs/bombing.md) | formulas compared with the game |
| [Day, weather, alliances](docs/day.md) | what happens between turns |
| [Economy](docs/economy.md), [evolution of the models](docs/evolution.md) | income, purchases, upgrades |
| [Units and weapons](docs/units.md), [skills](docs/skills.md) | record formats, special abilities |
| [Combat scene](docs/scene.md) | how a fight is staged |
| [Texts, menus and hidden codes](docs/menus.md), [hidden editor](docs/editor.md) | five codes, and a complete map editor |
| [Sound](docs/sound.md), [modem](docs/modem.md) | drivers, music, play by telephone |
| [Cartridge](docs/cartridge.md), [routines](docs/routines.md) | map of the ROM and of the program |
| [Author and press](docs/press.md) | short summary, with sources |

## How far to trust it

A statement is given as fact only if the game confirms it in an emulator. Everything else is marked as read in the code, deduced or unknown. Each page ends with its verification.

The rewritten rules played the 43 scenarios twice, ten days each, and 80 whole games on trial maps: 7,904 side turns without a mismatch in the map, the units, the funds or the random seed. Six bug fixes have never met the situation they correct ([list](docs/bugs.md)).

To repeat the comparisons:

```
python3 tests/test_gamemap.py ROM       # the 44 maps
python3 tests/test_game.py ROM small 1  # a whole game, both engines
sh tools/setup.sh                       # fetches and builds the emulator, needed by most of the other tests
```

The tests that drive the emulator also need NumPy and Pillow.

## Rights and credits

The game belongs to its rights holders (Sega, SystemSoft). It is studied here as a technical and historical object. Files built from the ROM go to `build/`, which is not versioned: do not redistribute them.

Fetched separately, not included: [Genesis Plus GX](https://github.com/ekeeke/Genesis-Plus-GX) (Charles MacDonald, Eke-Eke; non-commercial licence) and [Musashi](https://github.com/kstenerud/Musashi) (Karl Stenerud, MIT). The names "Nemesis" and "Enigma" come from the Sonic community.

A study by Philippe Verhelst, carried out with Claude (Anthropic). Code under the MIT licence, documentation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): see [LICENSE](LICENSE).

This repository is generated from a working repository: changes made directly here would be overwritten.
