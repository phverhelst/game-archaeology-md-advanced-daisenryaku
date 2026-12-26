# Bombing

## A town (`$AE40`, `$AEB8`): verified

It takes a bomb, a V-1 or a V-2. Bombers (type 11) do not fly in rain or worse. Towns, airfields, ports, capitals, roads and bridges can be targeted, but not one's own capital.

```
chance % = accuracy × 10 + experience / 10
bombs    = vehicles × rounds per vehicle
```

Each bomb on target removes **20 durability points**. Experience gains the points destroyed divided by the strength. At zero:

- the cell becomes a ruin, which engineers can rebuild for 500;
- if it was the capital, the side falls back on another one, or it is eliminated.

**Good aim is expensive for the enemy**: a town at 40 only brings in 40 per day ([economy](economy.md)). Bombing an ally breaks the alliance.

## The V-1 and the V-2

- **V-1**: lands on the target like a plane, and disappears after the attack.
- **V-2** (`$B18A`): fires from afar. A first roll, accuracy × 10 − 5 × (distance − 2) + experience / 10, decides whether the salvo arrives; otherwise it falls to one side **without destroying anything**. The weather makes no difference. Verified.

## The atomic bomb (`$B062`): verified

It starts as an ordinary bomb, then, hit or miss:

- all ground units at a distance lower than or equal to the **attacker's number of vehicles** disappear, friends included. Planes, ships, trains and fixed works escape;
- the terrain within the same radius is razed; capitals keep their cell, with zero durability (verified). At an even distance, the cells exactly above and below are razed twice: a forest there becomes a crater instead of a plain. And razing a capital already in ruins shifts the durability of every following building on the map by one place;
- model 265, the American "Enola Gay", becomes available (`$B118`).

## The scene (`$14D34`)

It is the combat scene, with a single side. The backdrop is whole, that of the target. The panel changes: PERCENT, BOMBING (bombs per vehicle), EXP, TOTAL. On the left, durability replaces strength and drops by 20 at each explosion.

- **Bombers**: they cross the screen and drop their bombs on the way.
- **V-1**: the machine itself is the projectile.
- **V-2**: three screens wide. The rockets rise with increasing speed for one second, the view rushes towards the target, then they fall back vertically, at 4 dots per frame.

As in combat, the result is computed beforehand (`$B328`). When no player is involved and the turn is hidden, `$B2E6` does the same computation without a scene.

## Verification

```
python3 tests/test_bombing.py ROM 1000
```

Durability, experience, ruin, lost V-1, victims of the atomic bomb, scene shown or hidden: no mismatch. The V-2 and the razed terrain are verified by `tests/test_ruleset.py`. The choice of the target and the weather are read in the code.
