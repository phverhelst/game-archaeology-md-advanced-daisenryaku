# How the computer plays

36 KB of code, from `$19B7C` to `$22C27`. Everything is rewritten in `rules/` and plays the same games as the cartridge, move for move ([ruleset.md](ruleset.md)).

## Its turn (`$19E7A`)

It does not simulate moves ahead. It reviews its army about thirty times, and each pass concerns a single trade. A unit that has played drops out of the following passes. On screen, a word names the current pass.

| Order | Pass | What it does |
|---|---|---|
| 1 | 処分, 防衛 | removes what is useless, guards its capitals |
| 2 | 補充, 武装, 工事, 爆撃, 移動 | withdrawal, choice of loadouts, engineers, bombing, suppliers |
| 3 | 射撃, 占領, 補給, 索敵 | artillery, capture, resupply, reconnaissance |
| 4 | 攻撃 | attack, twice: first the good targets, then the others |
| 5 | 乗車, 迎え, 揚陸, 輸送, 合流 | transports, mergers |
| 6 | the same, towards distant goals | several turns ahead |
| 7 | 戦場, 鉄道, 侵攻 | everything left advances to the front, trains, suppliers behind |
| 8 | purchases | |

## Its target

- **A single capital**: the enemy one nearest to its own (`$20462`), chosen at each turn. Allied sides do not consult each other.
- **The value of a target** (`$1ADE6`) is added to the expected damage: 10 points per cell inside 16 cells from *its* capital, 40 for a loaded transport, 10 for infantry, or 40 if it threatens a town, 45 for a bomber, 25 for a transport ship.
- **The interest** (`$1FDF0`): expected damage, minus a third of the retaliation, plus that value. A type-against-type table (`$22D54`) first says whether it deigns to attack: 0 never; 1 to 3 only in the second pass; 4 from the first pass if the target has a value; 5 from the first pass. The Computer tab reads it in the ROM.

### The attack pass, verified (`$1ABE6`)

1. A loaded transport, infantry or engineers only venture into it 17 times out of 256.
2. For each visible enemy nearer than its speed, the interest above, minus 10% per vehicle of difference, in either direction.
3. The six cells around the target receive that score, plus the protection of their terrain. A cell keeps the best one.
4. It goes to the cell with the best score. Between equals, a draw from 0 to 15 moves along the list: if there are few of them, it is almost always the southernmost.
5. Once there, it chooses again among the adjacent enemies. So it is not always the target that attracted it.
6. Tank destroyers and towed anti-tank guns only attack without moving.

`rules/computer.py` returns the same cell and the same target as the game over 5,937 decisions (`tests/test_ai.py`).

Three flaws found along the way:

- **It fears itself.** The dreaded retaliation is computed with the attacker's weapons instead of the enemy's (`$1FFF0`). Fixing this changes nothing measurable on the small map ([character.md](character.md)).
- **A fear never felt.** Infantry threatening a town should be worth 40 instead of 10. The routine that spots it (`$1AEBE`) is never called.
- **A score that overflows.** When choosing the neighbour, the score is not capped and starts again from zero after 255; a very valuable target, right next to the capital, can be disdained.

## Alert (`$22A3C`)

It measures the path of the visible enemies to its capital: 2 at less than 6 movement points (6 cells for a plane), 1 at less than 18. On alert, the invasion stops: only artillery still advances (`$1DD6A`). At 2, the order of purchases changes: anti-tank and flak first.

## Taking towns (`$1A02E`, `$19FC8`): verified

Each town to take is worth 200, minus the distance (rounded to 4), minus a quarter of its distance to **its own** capital. A town already started comes before everything.

- **One unit out of two counts the other way round**: depending on the parity of its rank in the army, it prefers towns close to home or the most distant ones. It is its way of covering both the rear and the front.
- In the distant passes, a foot soldier gives up a town beyond its reach for the turn if another is already less than 6 steps away; not around the targeted capital.
- A transport aims for the surroundings of the towns. It unloads if a town is within walking distance, if the target is less than 6 cells away, or if it is almost dry.

## Purchases (`$207EE`): verified

Thirty-two wishes taken in order. Each one asks: is it needed? a slot? a free cell? enough to pay? Then a draw chooses the cell; a free capital is taken automatically. The Computer tab gives the list, `Buyer` in `rules/computer.py` the exact conditions.

If it has a human among its enemies, it **only counts the human's army** to decide (`$227F0`).

Type by type, with a quota each time: tanks up to half the army, artillery up to a fifth, fighters according to the enemy planes, anti-tank only if armour approaches… In general one unit per type and per turn, with one chance in four of taking another. Below 8,000 in funds it becomes thrifty (`$22B36`).

## Withdrawal (`$1E580`): verified

Below 4 vehicles, a unit may go home: 25% chance without experience, up to 100% at 250. So it protects its veterans. A depleted unit with 4 vehicles or more only thinks of it in the distant passes, one time out of four. The refuge chosen is the nearest as the crow flies, provided a path leads there.

## Going to refuel (`$1B898`): verified

It leaves as soon as it has two turns of travel left, or less than a third of its ammunition. It goes to the nearest: base, surroundings of a supplier, or aircraft carrier within reach.

## Artillery (`$1B5BC`): verified

It fires without moving. Each target is worth 8 per vehicle of a loaded transport, 6 per vehicle of infantry, 2 otherwise, **plus a random 0 to 63**. Against an ordinary unit of 10 vehicles (20 points), it is therefore mostly chance that chooses.

## Engineers (`$1BF56`)

First what is within reach: rebuild a ruin, otherwise reinforce (capital 9, town 8, airfield 2). Failing that, they look for a bridge to build. The computer works out the path between the two capitals as if the destroyed bridges were standing, and gives the best score to the one that shortens it the most. Having reached the bank, they wait for the next turn to build.

## Suppliers (`$1C62A`, `$1E7E8`)

They go to a unit short of fuel or ammunition. The degree of the need is computed, then erased: they go to the nearest. A well-loaded truck "covers" 16 points around its goal, and the following ones go elsewhere. With nothing to do, they follow the ground unit farthest from the capital.

## Choosing the loadout (`$1DE92`)

At the base or next to a truck. A fighter takes bombs if the enemy has fewer planes than half of its own army. A torpedo bomber without a ship in front of it takes loadout 3. A bomber under attack changes one time out of four.

## Boarding and carrying (`$1B136`, `$1B3B8`, `$1CAB6`, `$1CE2C`, `$1D43A`)

- A foot soldier looks for a transport if it has nothing to take within three turns of walking; a towed gun, if it is far from the front.
- The transport goes to the point its passenger will reach at the end of its walk.
- Planes and ships leave loaded towards the targeted capital, and come back empty. A train advances along the track.
- An empty transport standing on a town to take moves aside at random when a foot soldier approaches.

## Advancing (`$1DA42`, `$1EF38`)

The bulk of the army walks towards the zone held by the targeted side. For each step, it traces the shortest path, then looks whether the stage falls within 3 cells of a gun that fires from afar. If so, it goes around and looks for the best protected neighbouring cell. On arrival, it makes the most of it: capture, unload, or attack a neighbour.

## The rest

- **Garrison** (`$1EC1C`): it guards its other capitals, never the one that is its headquarters.
- **Reconnaissance** (`$1D908`): light armour, and one fighter out of two if it has three, towards the middle of the path.
- **Bombing** (`$1C94A`): a capital is worth 250, a town 3, an airfield 2, a port 1. Distance does not count.
- **Merging** (`$1C40E`): same model, total within the strength; the one on the better terrain receives.
- **Removal** (`$1EA02`): engineers without a work within reach, a unit almost dry that nothing can reach.

## Does it cheat?

Hardly. It does not attack what it does not see (bit 7 of byte `$10`), and it buys with its funds, at the same price. One exception: to go around artillery, it also counts the guns **hidden by the fog** (`$20316`). It cannot attack them, but it avoids their surroundings.

The spotting level (`$CC27`, routine `$128FE`) says to whom the fog applies:

| Level | Fog for |
|---|---|
| 初級 | nobody |
| 中級, imposed in the campaign | everybody |
| 上級 | the player only |
| 下級 | the computer only |

## Its errors

Twenty-three, all reproduced and each fixable separately: [bugs.md](bugs.md). The most telling:

- **It sometimes merges a unit with itself.** It leaves for a neighbouring cell and finds there its own reflection, on the cell it is leaving. The unit doubles, or disappears.
- **It fears itself.** The dreaded retaliation is computed with its own weapons (`$1FFF0`).
- **It never launches its V-2s.** The routine waits for a player to point at the target on screen.
- **Its search for shelter is almost useless.** Except when going around, the result is written to the wrong place.
- **Its review of the enemy artillery stops too early**: after one enemy examined, two absent units or two of its own in a row are enough.

## Verification

`tests/test_game.py` plays whole games and compares everything; the figures are in [ruleset.md](ruleset.md). By pieces, same position and same randomness, no mismatch:

| Decision | Cases |
|---|---|
| Possible movement (costs and marks of the 4,096 cells) | 1,974 |
| Attack: from where, and whom | 5,937 |
| Capture, unloading | 2,035, 2,177 |
| Purchases of a whole turn | 1,200 turns, 5,556 units |
| Long-range fire, withdrawal, resupply | 1,429, 1,491, 1,490 |
| The 19 other passes (`tests/test_passes.py`): scores of the 4,096 cells, allowed cells, first deed | about 1,490 each, 28,000 in all |
