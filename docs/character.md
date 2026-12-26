# The character of the computer

Two views of the same AI. [computer.md](computer.md) and `rules/computer.py` say **why** it acts. This page says **what comes of it**, measured over whole games.

This AI has learned nothing: it is made of thresholds, tables and an order of passes. But it can be measured like a model whose inside is unknown, then one piece can be removed to see what changes.

```
python3 engine/measure.py ROM deeds 2 12         # records every deed over the 43 scenarios
python3 engine/measure.py ROM traits 300         # removes a trait from one side, small map
python3 engine/measure.py ROM traits 100 large   # or islands
```

One process per core. On 2 cores: 8,100 games of the small map in 15 minutes, 3,000 of the large one in 28.

## What it does

86 games, two per scenario, twelve days at most, all sides played by the computer: 49,540 deeds, 32,358 of them attacks.

| Attacker's strength compared with the target | Attacks | Loses | Inflicts | Cost per 1 inflicted | Target destroyed | Attacker destroyed |
|---|---|---|---|---|---|---|
| at least 4 fewer | 2,270 | 0.87 | 1.64 | **1.25** | 3% | 19% |
| 1 to 3 fewer | 4,417 | 1.04 | 2.05 | 0.67 | 2% | 7% |
| equal | 8,469 | 0.86 | 3.18 | 0.42 | 7% | 1% |
| 1 to 3 more | 8,006 | 0.81 | 2.28 | 0.37 | 14% | 0% |
| at least 4 more | 9,196 | 0.34 | 1.95 | **0.15** | 44% | 0% |
| **all** | 32,358 | 0.72 | 2.35 | 0.38 | 18% | 2% |

"Loses" and "inflicts" are in vehicles; the cost compares prices. Shots that strayed to another cell count as zero.

- **It finishes off the wounded.** The most frequent case is an attack with at least four more vehicles.
- **It also attacks at a loss.** 7% of its attacks start very weakened and cost it more than they bring in. The penalty of 10% per vehicle of difference applies both ways: it does not tell the strong from the weak.
- **Its best moves** are towed artillery, without losses, and the dive bomber (0.15). Its tanks trade almost evenly (0.76).
- **It buys planes.** The fighter takes 26% of the money for 9% of the units; the tank 12%.

Comparing nations would say nothing about the AI, which is the same for all: the difference comes from the equipment and the scenarios.

## What each trait is worth

### How to read a figure

1. **Two equal sides**, played by the same AI, with the same starting units.
2. **One prohibition**: a single pass is skipped, for only one of the two sides.
3. **The count**, on the last day: the price of all vehicles still standing. In an even game, each side has half of it.

The effect is the distance to that half, in points. "Engineers, −36.9" means: the side deprived of engineers ends with 50 − 36.9 = **13%** of what remains on the field, the other with 87%. A positive effect means it does better without. The explorer page directly shows the 13%.

A same habit gives three figures because each map offers it more or fewer occasions to serve. So compare **the columns of one row** to see what the map changes, and **the rows of one column** to see what matters most. An effect of exactly 0.0 means the pass never acted: the map does not judge it.

### The three maps

| | Small | Large | Islands |
|---|---|---|---|
| Size | 14 × 10 | 26 × 16, rotated by half a turn | the large one, cut by the sea |
| Content | a river, a bridge, 4 neutral towns | towns, airfields, ports, a road between the two capitals | same, without the road |
| Host scenario | 0 (1939) | 37 (June 1944) | 37 |
| Duration | 25 days | 30 days | 30 days |
| Games | 8,100, 300 per trait | 3,000, 100 per trait | 3,000, 100 per trait |
| Question asked | the duel of a few tanks | a complete war on land | the sea between the two |

The host scenario supplies the date, hence the available models, and the sides. 95% margins.

| Trait removed | Small | Large | Islands |
|---|---|---|---|
| purchases | **−39.6** ± 1.9 | **−49.7** ± 1.2 | **−40.0** ± 1.9 |
| engineers | (absent) | **−36.9** ± 2.2 | **−16.5** ± 2.0 |
| attack pass | **+8.3** ± 2.5 | **−33.8** ± 2.8 | −4.1 ± 1.7 |
| capture | −18.1 ± 1.4 | **−32.3** ± 2.4 | −12.0 ± 1.9 |
| automatic refuels | −7.1 ± 1.6 | −22.2 ± 2.2 | −5.5 ± 1.7 |
| artillery | −5.5 ± 1.8 | −6.2 ± 2.8 | −2.6 ± 1.8 |
| going to resupply | −5.4 ± 1.9 | −4.3 ± 2.6 | −1.5 ± 1.8 |
| invasion | +3.8 ± 1.9 | −2.4 ± 2.8 | −0.5 ± 1.9 |
| reconnaissance | +3.6 ± 1.8 | +1.8 ± 2.7 | +1.7 ± 1.7 |
| boarding | −0.2 ± 1.8 | −1.5 ± 2.8 | +3.7 ± 1.8 |
| landing ships | (absent) | (no effect) | **+6.7** ± 1.8 |

### What holds on all three maps

**Its economy first.** Buying and capturing matter everywhere.

**Engineers are its annuity.** Reinforcing a building costs 10 per step of 5 points, one step per vehicle. And the durability of a town *is* its daily income ([economy](economy.md)). A unit of engineers costs 200, counts 10 vehicles and carries three loads: each load, for 100, brings in 50 **per day**, paid back in two days. Over ten games of the large map, the side without engineers holds on day 10 almost as many buildings (11.2 against 12.2), but their total durability is only half (648 against 1,304). Capture takes the town; engineers make it pay.

**Artillery and logistics** bring in a little, always in the same direction.

### What depends on the map

**The attack pass.** Vital on the large map, minor between two islands. On the small one, the side that does not attack keeps more units (+8.3) but fewer towns (−3.3), and it is eliminated in 9% of the games against 2%: it spares itself without winning. "Harmful" would therefore be saying too much. A first version of this page concluded that the computer was a poor tactician: that conclusion was drawn from a single map, and it was wrong. The difference between the maps is not explained.

**Crossing the sea costs it.** Between two islands, it loses less by staying at home. Its landings take almost no extra towns.

### What does not show

Merging, withdrawal, garrison, evolutions, "attacks everything" and the fix to the retaliation estimate give nothing consistent. For retaliation: +0.8, +3.6, then −2.1. With 29 rows per map, one or two leave the margins by pure chance: an isolated, weak effect proves nothing.

## What these figures do not say

- The opponent is always the same AI. Nothing says that a trait useless against it is useless against a human.
- "Value" is not "victory": almost all games run to the end of the time limit.
- On the small map, the two starting armies are identical, but one side buys German and the other Polish. Each trait is tried on both sides; the large map does not have this flaw.
- No trial map has a railway: trains are not judged.
- A trait removed is not a trait replaced: this measures what it contributes, not what a better one would do.

## Resuming this work

This study is a bonus: it does not serve to prove that the rewritten AI is faithful, which is the role of `tests/test_ai.py`.

### Where things are

| What | Where |
|---|---|
| The traits (name, address of the pass, C slipped into it) | `FIX` and `PASSES` in `engine/measure.py` |
| The maps | `TEXT` and `HALVES` in `engine/basic.py`, declared in `MAPS` of `measure.py` |
| A game, the final counts | `game`, `worth`, `towns` in `measure.py` |
| What the page displays | `explorer/character.js`; the texts are in `TRAIT` and `TESTS` of `index.html` |

Fields of a measurement file, as fractions: `effect` and `margin` (army; `margin` is the standard deviation, the 95% margin is 1.96 times larger), `towns` and `town_margin`, `eliminated` (share of the games in which the deprived side disappears), `eliminates_other`. The first entry is the control, without any prohibition.

### Redoing or extending

- **Redo a series**: `python3 engine/measure.py ROM traits 100 large` writes `build/traits-large.json`. The seeds are fixed (1000, 1001…): same code, same figures.
- **Add a trait**: a line in `PASSES` with the address of a pass that ends with `RTS`. It is read per side in the save memory, from byte 64 + rank.
- **Add a map**: a function that places everything in memory, then an entry in `MAPS` with its scenario and its two sides. It must be symmetric, otherwise the sides cannot be compared.
- **Halving the margin** requires four times more games.

### Open questions

1. Why does attacking bring in almost nothing on the small map? Change one thing at a time: the equipment (1939 or 1944), the duration, the size.
2. Trains, bombing, transport planes and "holding the position": they need a map with a railway, forts and targets to bomb.
3. Removing two traits together: are engineers still worth something without capture?
4. Measuring victory rather than value: let the games last until an elimination.
5. Profiles of different opponents: the same measurement against a corrected AI, once the remake is in place.
