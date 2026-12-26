# Combat

Read in the code from `$D6B2` to `$D992`, then verified by making the game play 20,000 random fights: survivors, experience and chances to hit are identical to those of the model (`explorer/rom.js`), random draws included.

## The chance to hit (`$DEA0`)

```
power    = effectiveness + attacker's experience / 10 − defender's experience / 20
chance % = power × (100 − defence) × (100 − terrain) / 10,000      (100 at most)
```

Each division is rounded down.

- **Effectiveness**: one of the weapon's five values, depending on the target (plane, armour, infantry, ship, submarine).
- **Defence**: the target's defence against air if the shooter is a plane, against ground otherwise.
- **Terrain**: protection of the target's cell. A plane never benefits from it, and a few weapons ignore it (animation `$1E`).
- **Experience**: from 0 to 250. A complete veteran thus gains 25 points of power and takes 12 away from the opponent.

The Japanese manual, read through a very damaged text recognition, seems to give "experience ÷ 2". That is not what the program does.

## The sequence

1. The weapon loses one round of ammunition.
2. Each vehicle fires a number of rounds specific to the weapon (byte 7: high 4 bits against a plane, low 4 bits otherwise). Each hit destroys one vehicle.
3. **Initiative** (`$D8EA`) decides the order; the fire is therefore not simultaneous, except when tied. It is the number displayed under 命中 for weapons of range 1. The higher fires first, and the other only fires with its survivors. When tied, both fire at the same time. The attacker has no other advantage: it may well take the first shot.
4. **Retaliation** only exists at range 1. The automatic weapon (`$DD7E`) is the one with the largest product "rounds × effectiveness". That product is stored in one byte: from 256 on it starts again from zero. Light and heavy cruisers, at 260 and 300, therefore retaliate with their small weapon.

What the screen shows of it is described in [scene.md](scene.md).

## Indirect fire (range 2 and more)

A single roll first decides whether the salvo arrives on the right cell:

```
accuracy × 10 − 5 × (distance − 2) + experience / 10 − 20 in a storm or blizzard
```

Otherwise it falls on one of the six neighbouring cells, at random, and strikes whatever is there, **friends included**, unless the weapon can do nothing to it. The target does not retaliate. Verified over 2,924 shots (`tests/test_ruleset.py`).

## The weather (`$DE4A`)

0 sun, 1 clouds, 2 rain, 3 storm, 4 snow, 5 blizzard.

- From clouds on, planes and ground or naval units can no longer attack each other.
- In a storm or blizzard, planes and ships no longer attack.

## Experience (`$DF82`)

For each surviving side, with its own chance to hit `p`, the opponent's `q` and its starting strength `n`:

```
gain = (q / p + 10 + opponent's experience / 2) × losses inflicted / n
     + opponent's strength × q / n / 2
```

One therefore learns faster by beating veterans, and danger pays even without destroying anything. The first term disappears if `p` is 0. Intermediate values are held in one byte.

## Randomness (`$5AF4`)

A 32-bit generator: multiplication by 41, then the high half receives the sum of the two halves. The game also draws a number from it at every displayed frame; waiting a fraction of a second therefore changes the result.

## Verification

```
python3 tests/reference_combat.py ROM 20000
node tests/test_combat.js ROM build/fights.json
```

The bombing of towns has its own test ([bombing.md](bombing.md)). Not covered: snowy or muddy cells, manual choice of the retaliation.
