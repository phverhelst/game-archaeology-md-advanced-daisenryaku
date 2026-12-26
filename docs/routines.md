# The routines

The program consists of 34,637 instructions, 133,230 bytes: 12.7% of the cartridge. The Routines tab disassembles them from the chosen ROM; no listing is published here.

`explorer/code.js` contains 1,484 entry points, 788 of which have a name.

| State | Meaning | Number |
|---|---|---|
| V | rewritten, or executed separately, then compared with the game | 383 |
| R | role read in the code | 404 |
| ? | uncertain role | 1 |

The others are mostly continuations of a neighbouring routine, animation frames and the detail of the modem protocol.

## How they were found

By following the branches from the vectors, then the jump tables, the menus, the animation routines referred to by address, and finally the pieces that nothing calls but that decode cleanly. The latter may be dead code. A routine is everything that can be reached from its entry without passing through another entry.

## Landmarks

| Part | Addresses |
|---|---|
| Presentation, scenes | `$000200-$003779` |
| Library: video, decompression, randomness | `$004FC0-$005EA9` |
| Setting up a game | `$005EAA-$006A47` |
| Texts and menus | `$0079EE-$008FFF` |
| Commands, combat, resupply | `$00AA2A-$00F539` |
| Towns, menus, saves | `$00F53A-$0129FF` |
| Drawing of the map, staging of the fights | `$012A00-$0175B9` |
| Movement reach ([detail](movement.md)) | `$0193E2-$019B7B` |
| Reasoning of the computer ([detail](computer.md)) | `$019B7C-$022C27` |
| Modem ([detail](modem.md)) | `$0FA000-$0FC7FB`, `$0FD714-$0FFFFF` |

Four decompressions live side by side: Nemesis for the tiles (`$5B1E`), Enigma for the screen planes (`$5C60`), an LZSS for maps and texts (`$7B98`) and Kosinski (`$36DA`), which nothing calls.

## Verification

```
python3 tests/test_code.py ROM
```

The JavaScript disassembler (`explorer/m68k.js`) writes the same thing as Musashi for the 34,637 instructions. Out of 11,094 addresses executed in the emulator, none is missing from the trace.
