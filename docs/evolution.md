# The models: getting them, improving them, evolving them

690 models, linked by two tables. The Evolution tab displays them for each nation and each type.

## The table of the models (`$280EC`, 12 bytes)

| Byte | Meaning |
|---|---|
| `$00` | **line**: 0, 1, 2…; `$FF`: outside the lines |
| `$01` | line targeted by evolution; `$FE`: none |
| `$02-$03` | price of the development |
| `$04`, `$05` | year and month of entry |
| `$06` | nationality |
| `$07` | improvement group (`$2A144`, five models at most) |
| `$08-$09` | required predecessor, or none |
| `$0A` | scenario condition |

A **line** is a family: PzKw III, then IV, then Tiger and Panther. Within a line, versions follow one another by date: PzKw IVD, E, F2, G, H, J.

## 1. Having a model

A model has three states: to come, available, discarded.

- **At the start of a game**: everything earlier than the current month is available.
- **Afterwards**: through a paid offer. Rules and draw in [economy.md](economy.md).
- **A new version discards the previous one**: only the last one is still produced.
- **Each type has from 0 to 4 lines in production** (`$A2F4`); three for German tanks. When a fourth opens, the oldest closes. Developing the Tiger II thus puts an end to the PzKw III.
- **Lines open in order**: no line 4 without a model in line 3.

### The campaign route matters

Byte `$19` of the scenario must contain the model's condition:

| Bit | Present in | Models concerned |
|---|---|---|
| 1 | Baltic States (14) and what follows, except Cyrenaica, Egypt and Syria, Near East | 134, including PzKw IV F2, Panther, Tiger II |
| 2 | Arnhem and what follows | 20, including Bf 109K and Maus |
| 4 | Netherlands to Sea Lion, 1940 | 5, including Bf 110D |
| 8 | scenarios in Africa and the Near East | 20, mostly British |
| 16 | no scenario | 3, British |

(The Maus requires bits 1 and 2.) A detour through Egypt therefore delays heavy tanks, even if their date has passed. The scenario can also forbid a whole type.

## 2. Improving, 改良 (*kairyō*): verified

Towards one of the models of the group, if it is available **or discarded**.

- No experience required, and it is kept.
- At the base, without a passenger.
- Price: (new − half the old) × **current** strength, losses taken into account; both prices are those of one vehicle. The refill is included, replacements are not.

Example: PzKw IVG and IVH cost 80 per vehicle. Ten new IVHs cost 800; moving ten IVGs to IVH costs (80 − 40) × 10 = 400.

**Improve first, replenish afterwards.** With 4 IVGs left out of 10:

| Order | Computation | Total |
|---|---|---|
| improve, then replenish | 4 × 40 + 6 × 80 | 640 |
| replenish, then improve | 6 × 80 + 10 × 40 | 880 |

The difference is half the old price per missing vehicle, whatever the models.

This is where the tree branches out. A PzKw IVG can become IVH, StuG IV, Brummbär, Ostwind or IVSP. A unit thus changes type, from tank to assault gun for instance.

**Consequence**: refusing a new version does not prevent moving to it by improvement, without paying for its development. One only loses the right to produce it.

## 3. Evolving, 進化 (*shinka*): verified

Towards the **line** indicated, and more precisely towards the model its side produces in it that day.

- It takes exactly 250 experience, the maximum. It drops back to 0.
- At the base, without a passenger, at the same price as improvement.
- If the targeted line has already closed, the unit moves to the oldest line still open.
- If the line has no model yet, the evolution is refused.

A veteran on a PzKw IV therefore becomes a Panther or a Tiger depending on which was developed last.

## Which to choose?

| | Improve | Evolve |
|---|---|---|
| Experience required | 0 | 250 |
| Experience afterwards | kept | 0 |
| Leads to | a version or a variant | the next family |

At 250, a unit has 25 more points of power when attacking ([combat](combat.md)). Evolving sacrifices them. The computer evolves as soon as it can (`$EE48`).

## Outside the lines

64 models, including the PzKw IVSP and the StuH 42, never appear in production. They arrive for free on their date and can only be obtained by improvement, or at the start of a scenario.

## Verification

```
python3 tests/test_evolution.py ROM 2000
```

Random situations: the game's answer, price, model obtained, list of the improvements. No mismatch. Development is verified by `tests/test_economy.py`.
