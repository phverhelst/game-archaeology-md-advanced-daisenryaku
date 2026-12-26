# The combat scene

**To be seen in motion** in the Combat tab of the explorer, which runs these routines: [engine.md](engine.md).

Three separate stages: **compute**, **prepare the shots**, **show**. When the scene opens, everything is already decided.

## 1. The result first (`$D8D4`)

Two records of 32 bytes describe the duel: `$FFD060` the attacker, `$FFD080` the defender.

| Byte | Content |
|---|---|
| `$00-$03` | the four numbers displayed: attack, opponent's defence, opponent's terrain, chance to hit |
| `$04`, `$05`, `$06` | rounds per vehicle, vehicles firing, vehicles left |
| `$07` | initiative |
| `$08`, `$10`, `$14`, `$18` | addresses: unit, its vehicles on screen, its projectiles, vehicles opposite |
| `$0C`, `$0D` | terrain of its cell, animation of the weapon |
| `$1C`, `$1D` | strength and experience displayed |

**Initiative decides the order.** `$D8EA` compares the two bytes `$07`. The higher fires, then the other with its survivors. Only when tied is the fire simultaneous. The screen lights "INITIATIVE" under the name of the first shooter (`$146BE`); no indicator lights when tied.

`$DC6C` then draws one number per round, in two ways:

- **hidden fight**: it counts the losses, nothing more;
- **shown fight**: for each round, it also fills a projectile record, with its exact target or the mark "missed".

Each projectile on screen is therefore a real draw. Ten vehicles with two rounds make twenty projectiles, and the table has exactly twenty slots per side: no model exceeds that total.

## 2. To show or not (`$E0E0`)

| Setting 戦闘画面速度 | Effect |
|---|---|
| REAL | complete scene, except for two computers hidden by the fog |
| AUTO | scene if a player takes part, otherwise panel |
| FAST | panel only: three pauses of one second (`$149D8`) |

When two computers clash in a turn hidden by the fog, nothing is shown.

## 3. The backdrop: two half-screens (`$156B8`)

**The attacker is always on the right, the defender on the left.** The backdrop is composed as follows:

1. a common sky, according to the weather (`$14456`);
2. if the two cells have the same terrain, a single backdrop across the whole width;
3. otherwise, `$15908` draws the left half with the defender's terrain, and `$159CC` the right half with the attacker's;
4. in the middle, a join: `$157E0` chooses in a 15 × 15 table the variant of each half that suits its neighbour.

The halves are pieces (`$5EA48`, 6 bytes: position, size, picture). The same drawing serves on both sides, flipped as in a mirror. Rain, storm and snow change the palette (`$15AE8`).

As soon as a plane takes part, there is no more terrain: a sky fills the whole screen.

**Fire from a distance.** The backdrop is three screens wide: the attacker, a connecting plain or sea, the target. The view follows the shells at 7 dots per frame, over 640 dots at most.

## 4. The vehicles (`$15B2C`, `$15C64`)

One object per vehicle, ten at most, on four rows of depth: small at the back, large in front. The formation (`$17724`) depends on the kind of unit and on the terrain. In the mountains, the vehicles line up along the slope. A ship, a train or a fixed work is a single large drawing.

## 5. The sequence (`$15290`)

The scene lasts 400 frames, that is 6.7 seconds, whatever the fight.

| Frame | Event |
|---|---|
| 0 | sound specific to the unit (table `$15444`), the vehicles enter |
| 60 | the TERRAIN line becomes EXP |
| depending on the vehicle | the first shooter fires, then the second 45 frames later |
| 340 | the experience gained is displayed |
| 400 | back to the map |

Byte `$2E` of each vehicle says when it fires: 2 before, 1 at the same time, 0 after.

`$15DFC` launches the projectiles, with one behaviour per weapon (`$15F08`): bullets, shells, bombs, torpedoes, rockets. A hit flies to the designated vehicle. A miss leaves for a point taken at random among ten (`$191C6`). On impact (`$142EA`), the vehicle changes behaviour, explodes, and `$16BC0` takes one off the counter.

So the counter drops with the explosions, but the total was known from the start.

## 6. The trajectories, weapon by weapon

Byte 1 of the weapon chooses a line of `$15F08`. Speeds in dots per frame, measured in the emulator on one weapon of each kind; gravity adds 1/16 of a dot per frame.

| Kind | Weapons | Trajectory |
|---|---|---|
| `$0E`, `$0F`, `$10` | machine guns, rifles | straight, 8 |
| `$11`, `$12` | 15 to 40 mm guns | straight, 8 |
| `$13`, `$17-$19` | anti-tank and anti-aircraft guns, Panzerfaust, bazooka | straight, 8; the view follows beyond range 1 |
| `$14`, `$15` | howitzers, mortars, heavy artillery | arc, 8; about 93 frames of flight, 60 to 70 dots high |
| `$0A`, `$0D` | rockets | arc, 8; flickering flame |
| `$1E` | flamethrowers | straight, 8; three rotating frames |
| `$08` | bombs on a unit | keep the plane's 3 and fall |
| `$1A`, `$1B` | aerial torpedo | falls like a bomb, then runs straight at the target, at 4, once at water level |
| `$1C` | ship's torpedo | straight, 4 |
| `$1D`, `$1F` | depth charges, Molotov cocktails | slow arc, 4 |
| `$20`, `$21` | large bombs, atomic bomb | keep the plane's speed; fall time set by the row: 69, 58, 44 or 35 frames |
| `$06`, `$07` | V-1, V-2 | the machine is the projectile ([bombing](bombing.md)) |

**Straight**: a hit aims at the vehicle at every frame, and follows it if it moves. A miss keeps its starting angle.

**Arc**: the starting speed is computed so that the fall ends at the right place.

**On impact** (`$16682`): explosion, removal of a vehicle, smoke or a plume of water depending on the target. A lost bomb still explodes on the ground. A plane that is hit leaves the formation.

## Verification

```
python3 tests/test_scene.py ROM 3000
```

Same vehicles and same randomness, fight shown then hidden: same result and same state of the randomness afterwards, in line with a model that applies initiative. No mismatch. The backdrop, the formations and the sequence are read in the code and watched in the emulator over six staged fights: town, mountain, planes, artillery (two views), ships.

The bombing of a town has its own page: [bombing.md](bombing.md).
