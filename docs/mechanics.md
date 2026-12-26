# Index of the mechanics

Made by crossing the named routines of `explorer/code.js` with the documentation. **V**: rewritten and compared with the game. **R**: read in the code.

The rules marked V are rewritten in `rules/`, in a form made to be reused elsewhere, and play whole games identical to those of the cartridge ([ruleset.md](ruleset.md)). `python3 tests/test_ruleset.py ROM 3000` replays each one over thousands of situations drawn from real games of the 43 scenarios, and compares the map, the units, the sides, the durabilities and the randomness.

The list of the game's bugs, to keep or to fix in a remake, is in [bugs.md](bugs.md).

| Mechanic | State | Page |
|---|---|---|
| Income, repairs | V | [economy](economy.md) |
| Production, prices | V | [economy](economy.md) |
| Fuel, ammunition, replacements at the base | V | [economy](economy.md) |
| Resupply by truck or ship | V | [skills](skills.md) |
| Development of the models | V, player's screen R | [economy](economy.md) |
| Evolution, improvement, tree of the models | V | [evolution](evolution.md) |
| Money from one scenario to the next | V | [economy](economy.md) |
| Deployment, reserve | V for the allowed cells | [scenarios](scenarios.md) |
| Movement, zones of control, ambushes | V | [movement](movement.md) |
| Transport, gliders | V | [skills](skills.md) |
| Combat, retaliation, indirect fire, experience | V | [combat](combat.md) |
| Combat scene | V for the result, R for the staging | [scene](scene.md) |
| Bombing of towns, V-1 | V | [bombing](bombing.md) |
| V-2, scattered salvos | V | [bombing](bombing.md), [combat](combat.md) |
| Atomic bomb | V | [bombing](bombing.md) |
| Capture, fall of a capital | V | [skills](skills.md), [scenarios](scenarios.md) |
| Works of the engineers, two railways | V | [skills](skills.md) |
| Crash of dry planes, thaw | V | [skills](skills.md), [day](day.md) |
| Merging, march, automatic orders | V | [day](day.md) |
| Weather, state of the ground | V | [day](day.md) |
| Spotting | V | [day](day.md) |
| Alliances, elimination | V | [day](day.md) |
| Victory, campaign, passage from one scenario to the next | V for the army and 131 outcomes out of 132 | [scenarios](scenarios.md) |
| Computer | V, except its V-2s, which it never launches | [computer](computer.md) |
| Editor, modem, sound, menus | see each page | |

Still open: bytes `$12-$15` of a unit.

This index starts from the named routines. A mechanic hidden in a nameless routine could still be missing.
