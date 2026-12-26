"""The rules of rules/ruleset.py against the cartridge: same situation, same randomness, then comparison of all the game memory
(map, units, sides, durabilities, seed). The situations start from real games, scrambled at random.
Usage: python3 tests/test_ruleset.py ROM [cases per rule=2000] [rule]"""
from trials import *
TESTS = {}
def test(f): TESTS[f.__name__] = f; return f

@test
def start_of_turn(j):
    c = j.active
    if rng.random() < .4:
        for u in rng.sample([u for u in j.units() if u.in_play], 9): u.x, u.y = min(63, max(0, c.x+rng.randrange(-4, 5))), min(63, max(0, c.y+rng.randrange(-4, 5)))
    av, _ = play(j, 0x899A); j.start_of_turn(); compare('start_of_turn', j, av)
@test
def thaw(j): av, _ = play(j, 0x8E26); j.thaw(); compare('thaw', j, av)
@test
def vision(j):
    j.m[0x4000:0x4200] = bytes(512); av, _ = play(j, 0x12776); e.go(0x126E4); seen_ones = j.seen_cells(); state = {c for c in range(4096) if e.ram[0x4000+c//8] >> c % 8 & 1}; b = j.fog()
    hidden = [(bool(e.ram[u.a+16] & 128), b and u.cell not in seen_ones) for u in j.units() if u.in_play]; compare('vision', j, av, cells=(seen_ones, state), hidden=([x for x, _ in hidden], [y for _, y in hidden]))
@test
def alliance(j):
    j.active.allies = rng.randrange(256); a = rng.randrange(9); av, _ = play(j, 0xB540, d0=a); j.break_alliance(a); compare('alliance', j, av)
    for i in range(8): j.side(i).allies |= rng.choice((0, 1, 255))
    av, _ = play(j, 0xB80A); compare('end between allies', j, av, end=(j.all_allied(), bool(e.r[0])))
@test
def elimination(j):
    v = rng.choice([i for i in range(8) if j.side(i).team and i != j.active_side] or [0]); blast = rng.random() < .3
    if v == j.active_side: return
    j.m[0xCDBB] = v; i = j.active_side; j.m[0xCC17] = 255 if blast else i; av, _ = play(j, 0xB616); j.eliminate(j.side(v), None if blast else i); compare('elimination', j, av)
@test
def merging(j):
    u = in_play(j, lambda u: not u.aboard and not u.carrying and not u.model.single_piece); 
    if not u: return
    v = in_play(j, lambda v: v.n != u.n and not v.aboard and not v.carrying)
    if not v: return
    j.m[v.a+2:v.a+4] = j.m[u.a+2:u.a+4]; v.strength = rng.randrange(1, v.model.strength+1); bring_closer(j, u, v); direction = rng.random() < .5; choose(j, u); j.m[0xCD42:0xCD46] = long(ptr(v.a)); av, _ = play(j, 0xEDD4, d0=0 if direction else 1); j.merge(u, v, direction, hidden=bool(j.m[0xCDD2])); compare('merging', j, av)
def near_a_supplier(j, u):
    v = in_play(j, lambda v: v.n != u.n and v.model.supplies and not v.aboard) or in_play(j, lambda v: v.n != u.n and not v.aboard and not v.carrying)
    if not v: return
    if not v.model.supplies:                                                    # turns a unit into a truck or a supply ship
        q = rng.choice(SUPPLIERS); j.m[v.a+2], j.m[v.a+3] = q >> 8, q & 255; v.strength = rng.randrange(1, v.model.strength+1)
    for k in range(4): v.set_ammo(k, rng.randrange(1, 100) if v.model.weapons[k].type == SUPPLIES else 0)
    bring_closer(j, u, v)
SUPPLIERS = [i for i in range(690) if Model(rom, i).supplies and Model(rom, i).strength]
@test
def resupply(j):
    u = in_play(j)
    if not u: return
    q = rng.random()
    if q < .45 and not u.aboard: j.put(u.cell, j.active_side+rng.choice(((9, 26), (9, 26), (18,), (36,))[u.model.base]))
    if q > .3: near_a_supplier(j, u)
    choose(j, u); av, _ = play(j, 0xE686); code = e.r[0] & 255; where = j.base(u); wanted = {None: 0, 'base': 3, 'ship': 2, 'truck': 0x81 if u.model.fuel_only else 0x82}[where and where[0]]
    compare('resupply base', j, av, code=(wanted, code)); seen['… '+(where[0] if where else 'none')] += 1
    if code and where:
        a0 = e.r[8]; av, _ = play(j, 0xE3C2, d0=code, a0=a0); full = j.resupply_unit(u, where); compare('resupply', j, av, full=(full, bool(e.ram[0xCDB8])))
ENGINEERS = 574
def engineers(j):
    u = in_play(j, lambda u: not u.aboard and not u.carrying)
    if u: j.m[u.a+2], j.m[u.a+3] = ENGINEERS >> 8, ENGINEERS & 255; u.strength = rng.randrange(1, max(2, u.model.strength+1)); u.set_ammo(0, rng.randrange(1, 9)); u.fuel = rng.randrange(60); j.active.nation = rng.choice((0, 1, 2, 3))
    return u
STRUCTURES = ('reinforce', 'fort', 'remove_fort', 'rail', 'remove_rail', 'bridge', 'route', 'rebuild')
@test
def works(j):
    u = engineers(j)
    if not u: return
    j.put(u.cell, rng.choice((1, 46, 48, 51, 52, 53, 68, 54, 55, 56, 57, 58, 59, 60, 9+j.active_side, 26+j.active_side, 18, 9))); choose(j, u); av, pc = play(j, 0xB88C)
    b = e.ram[0xCD74]; menu = {q for q, n in zip(('bridge', 'reinforce', 'fort', 'remove_fort', 'rail', 'remove_rail', 'route', 'rebuild'), range(8)) if b >> n & 1} | {'bridge'}; possible = j.possible_works(u); compare('works menu', j, av, menu=(possible, menu))
    what = rng.choice(sorted(possible)); k = u.cell
    if what == 'bridge':
        dx, dy = rng.choice(j.neighbours[u.y & 1]); x, y = u.x+dx, u.y+dy
        if not (0 <= x < 64 and 0 <= y < 64): return
        k = y*64+x; j.put(k, rng.choice((49, 50, 61, 62)))
    choose(j, u, 0); av, _ = play(j, 0xBF24, d0=STRUCTURES.index(what), d1=k & 63, d2=k >> 6); ok = j.works(u, what, k); seen['… '+what] += ok; compare('works', j, av)
@test
def transport(j):
    t = in_play(j, lambda t: t.carrying and not t.aboard); p = in_play(j, lambda p: not p.aboard and not p.carrying)
    if p and rng.random() < .8:                                                   # loads a random unit into a random transport
        q = rng.choice(BEARERS); t = in_play(j, lambda t: t.n != p.n and not t.aboard and not t.carrying)
        if t: j.m[t.a+2], j.m[t.a+3] = q >> 8, q & 255; j.put(t.cell, rng.randrange(1, 69)); p.x, p.y, p.aboard = t.x, t.y, True; j.m[t.a+10+rng.randrange(4)] = p.n-j.active.first_slot; t.carrying = True
    if t:
        _, p = rng.choice(t.hold); dx, dy = rng.choice(j.neighbours[t.y & 1]); x, y = t.x+dx, t.y+dy
        if j.on_map_area(x, y):
            for k, a in enumerate(t.model.weapons):
                if a.type == GLIDER: t.set_ammo(k, rng.randrange(2))
            place = next(k for k, v in t.hold if v.n == p.n); choose(j, t); j.m[0xCD7C:0xCD80] = long(ptr(t.a+10+place)); j.m[0xCD42:0xCD46] = long(ptr(p.a)); j.m[0xCD20] = j.m[0xCD21] = 0; j.m[0xCD1E], j.m[0xCD1F] = x, y
            possible = j.can_unload(t, p, x, y); av, pc = play(j, 0xC092); opened = pc == 0xC0D2; e.ram[:] = av; e.ram[0xCD7C:0xCD80] = av[0xCD7C:0xCD80]
            halts = pc if not opened else landing(j, x, y); seen['… unloads' if possible else '… refusal'] += 1; e.ram[:] = bytes(j.m); compare('can unload', j, bytes(j.m), permitted=(possible, halts is None))
            if possible: av, _ = play(j, 0xC246, d1=x, d2=y); j.unload(t, p, x, y); compare('unload', j, av)
    j = status(); u = in_play(j, lambda u: not u.aboard); v = u and in_play(j, lambda v: v.n != u.n and not v.aboard and any(j.m[v.a+10+k] > 127 for k in range(4)) and all(w.n != u.n for _, w in v.hold) and not any(w.n != v.n and not w.aboard and w.cell == v.cell for w in j.units()))
    if v: u.x, u.y = v.x, v.y; choose(j, u); av, _ = play(j, 0xBFC6); j.board(u); compare('board', j, av)
def landing(j, x, y):
    """The game refuses with a message ($D14C, $D15A) or sets the unit down ($C246, then the rest)."""
    e.ram[0xCD48] = 1
    try: pc = e.go(0xC10A, d1=x, d2=y)
    except RuntimeError: pc = None
    return pc if pc in (0xD14C, 0xD15A) else None
FAR = [(i, k) for i in range(690) for k, a in enumerate(Model(rom, i).weapons) if a.type < 128 and a.reach > 1 and Model(rom, i).kind != 43 and Model(rom, i).strength and any(a.effectiveness)]
V2 = [(i, k) for i in range(690) for k, a in enumerate(Model(rom, i).weapons) if Model(rom, i).kind == 43 and a.type == 7]
@test
def indirect_fire(j):
    u = in_play(j, lambda u: not u.aboard and not u.carrying); c = [v for v in j.units() if u and v.in_play and not v.aboard and v.side != u.side]
    if not c: return
    v = rng.choice(c); i, k = rng.choice(FAR); j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; u.set_ammo(k, 5); r = u.model.weapons[k].reach; u.x, u.y = min(63, max(0, v.x+rng.randrange(-r, r+1))), v.y; u.experience = rng.randrange(251)
    if rng.random() < .5: w = rng.choice(c); w.n != v.n and bring_closer(j, v, w)
    choose(j, u, k); j.m[0xCD42:0xCD46] = long(ptr(v.a)); j.m[0xCD8A:0xCD8E] = long(0x2B1F2+34*v.model.i); j.m[0xCD48] = 0; j.break_alliance(v.side); av, pc = play(j, 0xD6B2); q = j.fire_from_afar(u, k, v)
    state = (int.from_bytes(bytes(e.ram[0xCD44:0xCD46]), 'big')-UNITS)//24 if pc == 0xD73C else None; compare('indirect fire', j, av, target=(q and q.n, state)); seen['… '+('into the void' if not q else 'on target' if q.n == v.n else 'another unit')] += 1
    i, k = rng.choice(V2); j = status(); u = in_play(j)
    if u:
        j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; r = u.model.weapons[k].reach; X, Y = min(63, max(0, u.x+rng.randrange(-r, r+1))), min(63, max(0, u.y+rng.randrange(-r, r+1))); c = Y*64+X
        if not 2 <= distance(u.x, u.y, X, Y) <= r: return
        choose(j, u, k); av, pc = play(j, 0xB236, a0=ptr(MAP+c)); compare('V-2', j, av, arrived=(j.launch_v2(u, k, c), pc == 0xAEB8))
@test
def atomic_bomb(j):
    u = in_play(j, lambda u: not u.aboard and u.model.airborne)
    if not u: return
    if rng.random() < .5: q = in_play(j); u.x, u.y = j.active.x, j.active.y
    choose(j, u); n = u.strength; x, y = u.x, u.y; av, _ = play(j, 0xB062)
    for v in j.units():
        if v.in_play and not v.aboard and not v.model.airborne and not v.model.single_piece and distance(x, y, v.x, v.y) <= n: j.remove(v)
    j.raze(x, y, n)
    if u.in_play: j.finish(u, u.fuel)
    compare('atomic_bomb', j, av)
@test
def leaving_reserve(j):
    c = j.active; x, y = min(63, max(0, c.x+rng.randrange(-6, 7))), min(63, max(0, c.y+rng.randrange(-6, 7))); j.put(y*64+x, rng.choice((j.cell(y*64+x), c.i+9, c.i+18, c.i+26, c.i+36, 1))); j.m[0xCDE6] = 0
    av, _ = play(j, 0x101A8, d1=x, d2=y); state = {b for b in range(4) if e.r[0] >> b & 1}; compare('leaving_reserve', j, av, bases=(j.bases_here(x, y), state))
@test
def automatique(j):
    av, _ = play(j, 0x1159C); j.automatic_refuels(); compare('automatic refuels', j, av)
    j = status()
    for _ in range(3):
        u = in_play(j, lambda u: u.model.capture and not u.aboard)
        if u: j.put(u.cell, rng.choice(range(8, 45)))
    av, pc = play(j, 0x11518); j.automatic_captures() if pc != 0xB730 else None
    if pc != 0xB730: compare('automatic captures', j, av)
    j = status(); u = engineers(j)
    if u: j.put(u.cell, rng.choice((9, 26, 18, 1))+j.active_side); av, _ = play(j, 0x11498); j.automatic_works(); compare('automatic works', j, av)
@test
def menu(j):
    u = in_play(j)
    if not u: return
    choose(j, u); av, _ = play(j, 0xAA2A); b = e.ram[0xCD74] << 8 | e.ram[0xCD75]; state = {q for q, n in dict(do_capture=15, works=9, merge=10, unload=11, take_off=8, bomb=13).items() if b >> n & 1}; compare('menu', j, av, commands=(j.commands(u), state))
@test
def march(j):
    u = in_play(j, lambda u: not u.aboard and u.model.fuel and u.model.speed)
    if not u: return
    for v in j.units(): v.flags &= ~144                                        # no other march, no ambush (tests/test_pathing.js takes care of it)
    m = u.model; goal = rng.randrange(max(0, u.y-9), min(64, u.y+10))*64+rng.randrange(max(0, u.x-9), min(64, u.x+10)); u.acted = False; u.m[u.a+16] = u.flags & 0xE0 | 16 | goal >> 8; u.m[u.a+17] = goal & 255; u.fuel = rng.randrange(1, m.fuel+1); j.m[0xCC27] = 0; choose(j, u)
    j.m[0xCDD2] = 1                                                               # the animation waits for the screen, which the engine does not have
    if goal == u.cell: return
    av = bytes(j.m)
    def reach(budget, side):
        e.ram[0xCD4A] = m.movement; e.ram[0xCD52] = side; e.ram[0xCD4C:0xCD4E] = [0, budget]; e.ram[0xCD4E], e.ram[0xCD4F] = u.y, u.x; e.go(0x193E2); return bytes(e.ram[0x5000:0x6000]), bytes(e.ram[0x7000:0x8000])
    e.ram[:] = av; far, _ = reach(250, 16)
    if far[goal] == 255 or not far[goal]: return
    def way(k):                                                                 # the game's own, from the departure (excluded) to k
        e.go(0xAD92, d1=k & 63, d2=k >> 6); end = 0xCE00; L = []
        while (e.ram[end], e.ram[end+1]) != (u.x, u.y): L.append(e.ram[end+1]*64+e.ram[end]); end += 2
        return L[::-1]
    L = way(goal)
    cost, where = reach(min(m.speed, u.fuel), j.active_side); k, arrived = j.march_step(u.cell, L, {c for c in range(4096) if cost[c] != 255}, {c for c in range(4096) if where[c] & 1}, goal, {c for c in range(4096) if where[c] and not where[c] & 3}, way)
    seen['… march '+('to the goal' if arrived else 'on the spot' if k == u.cell else 'partial')] += 1
    try: e.ram[:] = av; e.go(0x11652)
    except RuntimeError: return
    v = State(rom, e.ram).unit(u.n); state = v.cell, not v.flags & 16; e.ram[:] = bytes(j.m); compare('march', j, av, arrival=(k, state[0]), fini=(arrived, state[1]))
for name, f in TESTS.items():
    if ONLY in name:
        for _ in range(N): f(status())
for k in seen: print(f'{k:28}{seen[k]:7}'+('' if k[0] == '…' else f'  mismatches {bad[k]}'))
for k, x in exemple.items(): print(k, x)
sys.exit(bool(sum(bad.values())))
