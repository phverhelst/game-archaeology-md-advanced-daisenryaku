# Texts and menus

The large font has 862 characters of 16 × 16 dots, 32 bytes each, from `$3C86A`. A text is a byte "length − 1" followed by codes; from `$FD` on, a code takes two bytes: `(c − $FD) × 256 + next + $FD` (`$81B8`). The interface texts go from `$EF108` to `$EFF97`.

A menu is a list of 10-byte lines: condition, address of the text, address of the routine, ended by `$FFFF`.

| Menu | Table |
|---|---|
| Preparation | `$621E` |
| End of turn | `$88E2`, `$88F8` |
| Development: pay or not | `$9708` |
| Unit | `$A7FE` (conditions computed by `$AA2A`) |
| After a move | `$A924` |
| Boarding | `$A96C` |
| Works of the engineers | `$BA4E` |
| Unit aboard | `$C36E` |
| Automatic march | `$CB00` |
| Town | `$F76C` |
| Map | `$10082` |
| Settings | `$1016A` |
| Sorting of the list | `$107DA` |
| All automatic | `$11348` |
| Save | `$11836` |
| Cancel or carry out: remove, improve, remove from the list, surrender, reload, sound | `$E806`, `$EF14`, `$10584`, `$11888`, `$118D2`, `$11E16` |
| Spotting, weather, system | `$12318`, `$1241E`, `$1250A` |

A search through the whole ROM finds no other table of this shape. The settings menus (sound, controls, all automatic, spotting, weather, system) have their own format.

```mermaid
flowchart LR
  T[Title screen] --> C1[CONTINUE] & C2[CAMPAIGN] & S[STANDARD]
  S --> P["Preparation: scenario, sound,<br>controls, spotting, weather, system"] --> J((Game))
  C2 --> J
  J -->|main button<br>on a unit| U["Unit"] --> A["After the move"]
  J -->|on a town| V["Deploy, produce"]
  J -->|secondary button| K["Map: list, situation,<br>income, development, all automatic"] --> R["Settings: save, sound,<br>controls, spotting, weather, system"]
  J -->|Start| F["End of turn"]
```

## The end of a Standard game (`$B730`)

The game writes the date, then one line per side: 完勝 (*kanshou*), decisive victory; 勝利 (*shouri*), victory; 引き分け (*hikiwake*), draw; 負け (*make*), defeat. The same result is written for **all** the sides present: one reads "Germany has won, Poland has won".

**Start held at that moment** replaces this table with the scenario's campaign scene (`$B760`). Verified; we have not seen it reported anywhere, without having searched in depth.

The 49 error messages follow one another from `$EF653`. The Menus tab of the explorer reads all these texts in the ROM and gives a romaji reading and an English translation, made by us. Kana are transcribed automatically; the reading of the kanji is entered by hand, in `READ` and `ERR_READ` of the page.

A table of 25 words (`$20786`) also names intentions: capture, attack, resupply, defend… They are the words displayed during the computer's turn ([computer](computer.md)).

## Mission orders and scenes

| Content | Index | Compressed block (LZSS) |
|---|---|---|
| 44 mission orders | `$23E5E` | `$23EB6` |
| 93 campaign scenes | `$252DE` | `$2539A` |

Once the block is unpacked, each line begins with a byte: number of characters minus one. Bit 7: empty line. Bit 6: last line. The characters are those of the large font. Both blocks are read in full, without a byte left over.

Each exit of a scenario (`$13-$18` of its record) gives a scene, then the next scenario. Scene 0 is used when the headquarters falls. Order no. 43 is a copy of no. 13 and is never displayed; no. 37 quotes the line by Verlaine broadcast by the BBC; no. 42 is a telegram from Tokyo.

`explorer/story.js` contains English summaries and romaji readings, made by hand. The texts themselves remain in the ROM.

## Hidden codes (`$7D40`, table `$85BE`)

An open menu remembers the directions pressed. Five sequences are recognised, to be entered as soon as the menu opens.

| Sequence | Where | Effect | State |
|---|---|---|---|
| right, left | title screen, then STANDARD | adds the line エディト (*edito*), the editor | verified |
| up × 3, then C | preparation, scenario loaded | settings of the sides: funds, nation, alliances, duration (`$698E`) | verified |
| right × 3, then 索敵 (*sakuteki*) | preparation, scenario loaded | fourth level 下級 (*kakyuu*): fog for the computer only | verified |
| left × 3 | menu 武装 (*busou*) | lifts the ban on the nuclear loadout (`$E232`); without it, error 15 | verified, [confirmed by Sega](https://www.sega.jp/fb/album/10_add/tech.html) |
| left, right, left, right | settings, then 操作 (*sousa*) | allows changing the controls in the campaign (`$12064`) | verified, confirmed by the same page |

```
python3 tests/test_codes.py ROM
```
