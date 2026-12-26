# Skills of the units

Read in bytes `$10-$11` and `$17-$19` of the record and in the equipment (byte 1 of the weapon). The explorer lists them.

| Field | Meaning | Read by |
|---|---|---|
| `$10-$11` | places aboard, 3 bits each: infantry, armour, vehicle, plane, gun | `$CE4E`, `$1CB60` |
| `$18` bits 0-1 | base: 0-1 town or capital, 2 airfield, 3 port | `$E6AC`, `$105D8` |
| `$18` bits 2-3 | accepted supplier: 1 truck, 2 ship | `$E770` |
| `$18` bit 4 | receives only fuel from a truck, no ammunition | `$E7CE` |
| `$18` bits 5-7 | category when carried, from 1 to 5 | `$194AE` |
| `$19` bit 0 | captures | `$AA54` |
| `$19` bit 1 | aircraft | `$DE4A` |
| `$19` bit 3 | engineers | `$AA62` |
| `$19` bit 4 | ship, train or fixed works: expenses not multiplied by the strength, does not merge | `$E418`, `$AA70` |
| `$19` bits 6-7 | supplies: 1 ground and air, 2 ships | `$E75E` |

Special equipment: `$82` fuel tank, `$83` materials, `$84` glider, `$85` supplies, `$21` atomic bomb.

## Capturing (`$B3FA`): verified

Points removed: strength × (5 + random 0 to 5 + bonus), without exceeding those of the town. Bonus according to defence against air ÷ 5: 0, 1, 2, 3, then 5. Experience gains the value in brackets. At zero, the town changes sides and starts again at 20; a capital brings in 150 more.

## Resupplying (`$E3C2`): verified

At its base: fuel, ammunition and replacements (a random number, depending on the model). Prices are in [economy.md](economy.md). If money runs short, the unit receives what it can pay for, and a neighbouring supplier tops it up.

- **Truck**: fuel and ammunition, paid from its load (supplies × number of trucks) and not from the funds. It gains 2 experience per unit served. It must be on the ground, and the unit served must be able to stop there.
- **Ship**: fuel and ammunition, paid from the funds.
- **Aircraft carrier**: a plane aboard is served as if by a ship.

Only the first suitable supplier of the army is used, even if it is almost empty.

## Gliders (`$C062`, `$195AC`): verified

A glider adds one place for infantry, one for a vehicle and one for a gun. It allows landing troops in flight, in sun or clouds, on the terrains allowed by table `$C1D8`: plain, snow, desert, road, airfields, frozen river and sea. Without a glider, a plane only unloads on an airfield. A probable oversight in that table: the airfield of side G2 is forbidden there, the only one of its kind. A glider is spent at every landing, even on an airfield where it serves no purpose.

## Fuel of the planes (`$8A08`): verified

A plane that has not moved loses half its speed (rounded up), except on an airfield that is its own or neutral. At zero it crashes with its passengers. Beware: parked on a **neutral** airfield, it consumes nothing, but still crashes if it is dry. A fuel tank gives back 15 as soon as that much is missing.

## Works (`$BF96`): verified

One load and 10 fuel per work. Prices: reinforcement 10 per step of 5 points, fortification 400, removing it 100, railway 150, removing it 100, bridge 300, road 100, destroyed building 500. Reinforcing also gives 1 experience per step, with at most one step per vehicle and a maximum durability of 250.

**Two railways.** The European one (cells 54, 57, 58) and the Russian one (55, 59, 60) do not have the same gauge. Four train models only run on the first, two only on the second. Engineers always lay their own side's track, including over the other's: that is how it is **converted**. Only track of one's own gauge can be removed; the other's is converted. The Urals have only Russian rails (460 cells), Normandy only European ones (257).

**A bug**: a new bridge should receive a durability of 50, but it is written on the cell of the engineers. If they stand on a town, it is the town that goes to 50 (computer); for a player, the value is lost.

## Evolving or improving (`$EEB8`, `$F092`): verified

Evolving (進化) requires 250 experience and resets it to zero. Improving (改良) requires none and keeps it. Both are done at the base and cost (new price − half the old one) × strength. The complete tree is in [evolution.md](evolution.md).
