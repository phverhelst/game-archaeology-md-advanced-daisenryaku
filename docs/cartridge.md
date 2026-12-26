# The cartridge

Version studied: Japan, 1 MB, CRC-32 `E0D5E18A`, SHA-1 `842430c0465d810576e75851023929fec873580d`. The checksum in the header (`D23B`) is right. A "Rev A" revision exists; it has not been compared.

The header (`$100-$1FF`) states:

| Field | Value | Meaning |
|---|---|---|
| Number | `GM 00005505-01` | Sega reference |
| Save memory | `RA`, `$200001-$20FFFF` | 32 KB on battery, odd bytes |
| Modem | `MOSEGA05,010` | the game declares the Mega Modem |

The save is signed "SUPER DAISENRYAK… BACKUP RAM", 1990 (`$11C1A`): the program descends, at least in part, from *Super Daisenryaku*.

## Map

1,048,576 bytes, that is 8 Mbit. The complete map, 70 zones, is in `explorer/code.js` and is displayed in the Cartridge tab, one dot per byte. A zone is "observed" if the game reads it in front of us, or if its blocks decode end to end with nothing left over; otherwise it is "deduced" from the code that refers to it.

| Family | Share |
|---|---|
| Pictures of the units | 32.3% |
| Screens, windows, backdrops | 22.8% |
| Maps and scenarios | 12.6% |
| Program | 11.8% |
| Sound | 6.6% |
| Texts and fonts | 5.5% |
| Rules: units, weapons, terrains | 4.8% |
| Modem mode | 2.9% |
| Empty | 0.6% |

The modem mode is almost a second program: its own font, screens and interrupt, and a driver signed "RS232C__SYS" (`$FD714`) with a CRC-CCITT table (`$FFB32`).

## The physical board

The content of the ROM says nothing about the chips. The header only confirms a 32 KB save memory on the odd bytes. Sega had a board that matches exactly, the 171-6021 (an 8 Mbit ROM and a static RAM of 32,768 bytes): probable here, not checked on a photograph.

## RAM

| Address | Content |
|---|---|
| `$FFA000` | map, 64 × 64 |
| `$FFB000` | 256 units of 24 bytes |
| `$FFC800` | eight sides of 32 bytes |
| `$FFCC10` | pointer to the side that is playing; its first 4 bytes are its funds |
| `$FFCD0C` | pointer to the chosen unit |
| `$FFCD10` | pointer to its record in the cartridge |

The detail (units, sides, grids) is in [architecture](architecture.md).
