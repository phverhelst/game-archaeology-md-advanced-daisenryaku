# Money, purchases and development

There are no separate purchase points: each side has a single purse, its funds (`+0` of its record, 4 bytes), which pays for everything.

## What comes in: verified

Once a day, after the turn of the eighth side (`$8D5E`, `$F6BC`):

**income = sum of the durability of its towns and capitals.**

An intact town is worth 100. Airfields, ports and bridges bring in nothing. Structures below 100 are first repaired by 10, then counted. Therefore:

- a captured town starts again at 20 and only regains its 100 after eight days;
- bombing an enemy town cuts off money, without having to take it;
- fog, encirclement and distance make no difference.

There is no other income: removing a unit refunds nothing, and taking a capital does not give you the loser's purse.

| Scenario, at the start | Player: funds, income | Enemies, combined income |
|---|---|---|
| 0 Poland | 10,000, 200 | 400 |
| 14 | 25,000, 1,200 | 5,300 |
| 33 | 5,000, 1,200 | 7,600 |
| 36 Urals | 25,000, 1,200 | 7,900 |

An average model costs 900 at full strength. In the Urals, you can finance about one unit per day, and the opponent almost nine.

## Producing (`$F708`, `$FC96`): price verified

**price = cost per vehicle × full strength.** The 生産 (*seisan*) menu appears on one's own cell if the army has a free slot. The new unit has its full strength, its fuel, the ammunition of the first loadout, no experience, and only plays the next day.

- **Where**: less than 6 cells from one's capital, depending on the cell ([rule](scenarios.md)).
- **How many**: one slot per unit, reserve included. It is the scenario's maximum, between 8 and 64.
- **What**: the models of one's nation, available, of a type the scenario allows. The screen only keeps the most advanced ones of each type (`$989A`): from zero to four depending on nation and type (`$A2F4`).

配置 (*haichi*) brings a unit out of the reserve at the same places, for free.

## Upkeep (`$E3C2`): verified at the base

| Expense, at its base | Price |
|---|---|
| Fuel | price of the model ÷ 20 per point and per vehicle |
| Ammunition | price of the weapon ÷ 10 per round and per vehicle; the old stock is taken back at the same price |
| Replacements | the price of a new vehicle, from 1 to 7 at most per resupply depending on the model |

Rounded up. Ships, trains and fixed works pay once, not per vehicle. If money runs out, the refill stops along the way.

Near a truck, nothing leaves the purse: it is the truck's load that goes down. It was paid for when the truck filled up. (Read in the code.)

## Developing a model (`$93FC`): verified for the computer

It is the least obvious expense, and the most important one in the campaign.

A model has an entry date. Those from before the start of the game are owned. **The later ones are not: they are offered, and you have to pay.** Cost: from 0 to 9,000, 2,000 for an average model.

At the start of a side's turn, a model is offered if:

1. its date has been reached;
2. the nation and the scenario allow it;
3. its predecessor, if it has one, has been offered and settled;
4. the draw succeeds: **one chance in 29 − day**. That is 1 in 28 on the first of the month, 1 in 2 on the 27th, certain on the 28th, impossible from the 29th to the 31st.

For the computer, the same draw serves for all the models of the turn: they arrive in a block or not at all.

**Refusing can be final.** If the model was to replace another, it is marked "discarded" and will no longer be offered or produced. A computer that is too poor loses it in the same way. A discarded model remains accessible through 改良 (*kairyō*). If it was filling an empty place, it will be offered again.

Sixty-four models outside the lines arrive for free, without an offer.

One draw per turn amounts to spreading the date of the offer at random, in equal shares, between today and the 28th. It is better to have the money ready from the start of the month.

The tree of the models, the scenario conditions and the improvements are in [evolution.md](evolution.md).

If a nation is led by both a player and the computer, the computer develops nothing.

## In the campaign (`$6832`): verified

**The purse does not pass from one scenario to the next.** The new scenario begins with its planned funds, plus a single day of income from the towns held at the end of the previous one. With 0, 5,000 or 60,000 in the purse at victory, the result is the same.

| Carries over | Does not carry over |
|---|---|
| the units, their model, their experience | money |
| the models developed or discarded | the towns, the map |
| | the alliances, reset to those of the scenario |

Between the two dates, each day elapsed offers a complete refill and from 1 to 7 replacements per unit, depending on the model. The game puts 999,999 in the purse during the operation (`$6914`).

So you must **spend before winning**: improve, evolve, produce, then take the last capital. Conversely, replacements can wait, since they will be free if the calendar leaves enough days.

**The models.** Between two scenarios (`$9868`), those whose date has passed become available, **except the German ones**. The player only gets those through offers. Offers missed because of a jump in the calendar are not lost: they come back in the next scenario, if its conditions allow it.

## And the computer?

Same prices, same purse. How it chooses is in [computer](computer.md).

## In the editor

Money there only serves the game that will follow: placing a unit is free, the game puts 100,000 in the purse while the menu is open, then restores the old sum (`$876C`). What you really set:

- the **starting funds**, from 1,000 to 30,000;
- the **income**, through the number of towns placed. A side without a town will never earn anything;
- the **unit quota**, which also limits purchases during the game;
- the **allowed types**, for production and development;
- the **date**, which decides which models are owned from the start.

## Verification

```
python3 tests/test_economy.py ROM 3000
```

3,000 random cases for each rule: income of the eight sides, repairs, date, weather, purchase of one of the 690 models, refill at the base, list of the models, development by the computer. No mismatch. The screen that makes the offer to the player is only read in the code.
