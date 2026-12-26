# Moving (`$193E2`): verified

## Costs

Table `$238FA`: 23 movement modes × 60 grounds, one byte, 255 = impossible. The ground of a cell depends on the state of the soil (`$2AB3A`: 12 bytes per type, 2 per state). Budget: the lower of speed and fuel. Fuel drops by as much.

The Terrains tab reads this table in the ROM. Worth noting: European and Russian trains do not run on the same rails, and only flying machines cross the Qattara Depression (`カッタラオウチ`).

## Zones of control

A visible enemy occupies its cell and controls the six neighbours. A unit that enters one stops. But the enemy only counts (`$19710`) if it **can hurt the unit** with the ammunition it has left (`$DD7E`):

- an unarmed truck, or a gun without ammunition, stops nobody;
- in any weather other than sun, planes and ground units no longer hinder each other.

A zone can be left at no extra cost, and the unit stops again at the first controlled cell.

## Where to stop (`$19420`)

One mark per cell, in `$FF7000`:

| Bit | Meaning |
|---|---|
| 0 | stop allowed |
| 1 | boarding possible |
| 2 | a visible enemy is adjacent |
| 3 | zone of an enemy |
| 6 | within reach |
| 7 | zone of a hidden enemy |

A unit boards (`$19564`, `$19534`, table `$19C28`) if the transport has a place of the right category, enough vehicles (each counts double for most land transports), and if it stands on a terrain that allows it.

## The path (`$AD92`, `$AB34`)

It is traced backwards from the destination. At the first cell controlled by a **hidden** enemy, the unit stops and must fight the one that can do it the most harm. If the cell is occupied by a hidden enemy, it stops just before (error 47). A loaded transport gains one experience point per movement point, without exceeding 250 (read in the code).

## Verification

```
python3 tests/reference_pathing.py ROM 3000
node tests/test_pathing.js ROM build/pathing.json
```

3,000 units drawn at random on the real maps, with hidden enemies, allies, passengers, weather and states of the ground: 529,711 cells reached, 5,833 paths, 455 of them interrupted, no mismatch.
