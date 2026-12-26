"""The decisions of rules/computer.py against the game's, on real positions scrambled.
Usage: python3 tests/test_ai.py ROM [cases=2000] [rule]"""
from trials import *
from computer import *
TESTS = {}; KINDS = collections.Counter()
def test(f): TESTS[f.__name__] = f; return f
def open_up(j, second, distant):
    """The computer's work memory at the start of a pass ($19E7A)."""
    c, m = j.active, j.m; m[0x800] = c.i; m[0x802], m[0x803] = c.y, c.x; m[0x804:0x808] = m[c.a+4:c.a+8]; m[0x820], m[0x821] = c.slots, c.allies; m[0x808], m[0x80A], m[0x85C] = distant, 0, second
    if rng.random() < .6: m[0xCDAA] = 0                                         # bad weather cancels too many attacks
def take(j, u): e.go(0x1FAD0, a0=ptr(u.a)); e.go(0x1EE6E, a0=ptr(u.a), a6=0x2B1F2+34*u.model.i, d3=u.n-j.active.first_slot, d0=2)
def near_an_enemy(j, u, v): 
    if rng.random() < .7: u.x, u.y = min(63, max(0, v.x+rng.randrange(-3, 4))), min(63, max(0, v.y+rng.randrange(-3, 4))); j.carry_along(u)
def couple(j):
    u = in_play(j, lambda u: not u.aboard); ai = Computer(j); l = [v for i in range(8) if ai.enemy(j.side(i)) for v in j.army(j.side(i)) if v.in_play and not v.aboard]
    if not u or not l: return None, None
    v = rng.choice(l); near_an_enemy(j, u, v); return u, v
@test
def target_capital(j):
    open_up(j, 0, 0); av, _ = play(j, 0x20462); c = Computer(j).target_capital()
    if c: compare('target capital', j, av, side=(c.i, e.ram[0x868]))
@test
def worth(j):
    u, v = couple(j)
    if u: open_up(j, 0, 0); av, _ = play(j, 0x1ADE6, a0=ptr(v.a), a6=0x2B1F2+34*v.model.i); m = e.ram[0x1000+v.cell]; compare('value of the target', j, av, worth=(Computer(j).worth(v, bool(m)), e.ram[0x830]))
@test
def exchange(j):
    u, v = couple(j)
    if not u: return
    open_up(j, 0, 0); av = bytes(j.m); e.ram[:] = av; take(j, u); e.ram[0x8BD], e.ram[0x8BE] = v.side, v.n-j.side(v.side).first_slot; e.go(0x1FFBA, a6=0x2B1F2+34*u.model.i); compare('expected exchange', j, av, exchange=(Computer(j).exchange(u, v), (e.ram[0x8BA], e.ram[0x8C8])))
@test
def attack(j):
    u, v = couple(j)
    if not u: return
    if rng.random() < .8: u.fuel = u.model.fuel; [u.set_ammo(k, a.ammo[u.loadout]) for k, a in enumerate(u.model.weapons)]
    second, distant = rng.randrange(2), int(rng.random() < .2); u.acted = False; open_up(j, second, distant); ai = Computer(j); av = bytes(j.m); c = j.active
    for w in j.army(c): w.acted = w.n != u.n                                    # a single unit to act
    av = bytes(j.m); e.ram[:] = av; take(j, u); e.go(0x1EEC8); cost, flagmap = bytes(e.ram[0x5000:0x6000]), bytes(e.ram[0x7000:0x8000])
    e.ram[:] = av; pc = e.go(0x1ABE6); state = None, None
    if pc == 0x1AFF2:                                                            # it chose a cell
        k = e.ram[0x838]*64+e.ram[0x839]; r = [int(x) for x in e.r[:16]]; memory = bytes(e.ram)
        e.go(0x1FB18); state = k, (e.ram[0x83A], e.ram[0x83B]) if e.ram[0x83A] != 255 else None
    q = (None, None)
    if ai.dares(u):
        k, w = ai.attack(u, cost, flagmap, second, distant); q = (k, None) if k is None else (k, w and (w.y & 63, w.x))
        if k is not None and w is None and (distant or u.model.kind in (18, 29)): state = state[0], None
    seen['… '+('gives up' if q[0] is None else 'attacks on the spot' if q[1] and q[0] == u.cell else 'moves and attacks' if q[1] else 'advances')] += 1
    compare('attack', j, av, options=(q, state))
def aim_at(j):
    """Target capital and "no way by land" flag, as at the start of the turn."""
    e.ram[:] = bytes(j.m); e.go(0x20462); e.go(0x22BD2); j.m[0x868:0x86C] = bytes(e.ram[0x868:0x86C]); j.m[0x80D] = e.ram[0x80D]
@test
def pathing(j):
    u = in_play(j, lambda u: not u.aboard)
    if not u: return
    m = u.model; n = min(m.speed, u.fuel); av = bytes(j.m); e.ram[:] = av; e.go(0x1FAD0, a0=ptr(u.a)); m_ = e.ram; vacant = rng.random() < .3
    m_[0xCD4A], m_[0xCD52] = m.movement, j.active_side | 16*vacant; m_[0xCD4C:0xCD4E] = [0, n]; m_[0xCD4E], m_[0xCD4F] = u.y, u.x; e.go(0x193E2); c, f = reach(j, u.y, u.x, m.movement, n, None if vacant else u)
    compare('movement', j, av, cost=(bytes(c), bytes(m_[0x5000:0x6000])), flagmap=(bytes(f), bytes(m_[0x7000:0x8000])))
@test
def capture(j):
    q = rng.random(); u = in_play(j, lambda u: not u.aboard and u.model.capture) if q < .6 else None
    if not u:
        p = in_play(j, lambda p: not p.aboard and p.model.capture); u = in_play(j, lambda t: not t.aboard and not t.carrying and not t.model.capture)
        if not u or not p: return
        i = rng.choice(BEARERS); j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; u.strength = u.model.strength; u.fuel = rng.randrange(u.model.fuel+1); p.x, p.y, p.aboard = u.x, u.y, True; j.m[u.a+10] = p.n-j.active.first_slot; u.carrying = True
    distant = int(rng.random() < .3); u.acted = False; open_up(j, 0, distant); aim_at(j); ai = Conqueror(j)
    for w in j.army(j.active): w.acted = w.n != u.n
    transport = not u.model.capture
    if transport and not ai.infantry_transport(u): return
    av = bytes(j.m); e.ram[:] = av; take(j, u); e.go(0x1EEC8); flagmap = bytes(e.ram[0x7000:0x8000]); e.ram[:] = av; pc = e.go(0x19FC8 if transport else 0x1A02E); state = e.ram[0x838]*64+e.ram[0x839] if e.ram[0x838] != 255 else None
    k = ai.capture(u, flagmap, distant); seen['… '+('transport ' if transport else 'foot soldier ')+('aims for a town' if k is not None else 'aims for nothing')] += 1; compare('capture', j, av, cell=(k, state if pc == 0x1A37E else 'did not act'))
@test
def dropped(j):
    p = in_play(j, lambda p: not p.aboard and p.model.capture); u = in_play(j, lambda t: not t.aboard and not t.carrying and not t.model.capture)
    if not u or not p: return
    if rng.random() < .8: i = rng.choice(BEARERS); j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; u.strength = u.model.strength; [u.set_ammo(k, rng.randrange(2)) for k in range(4)]
    u.fuel = rng.choice((3, 40)); towns = [k for k in range(4096) if j.kind(k) in (TOWN, CAPITAL) and j.nature(k) & 15 != j.active_side]
    if towns and rng.random() < .7: k = rng.choice(towns); u.y, u.x = min(63, max(0, (k >> 6)+rng.randrange(-2, 3))), min(63, max(0, (k & 63)+rng.randrange(-2, 3)))
    p.x, p.y, p.aboard = u.x, u.y, True; j.m[u.a+10] = p.n-j.active.first_slot; u.carrying = True; open_up(j, 0, 0); aim_at(j); av = bytes(j.m); e.ram[:] = av; take(j, u); e.ram[0x838], e.ram[0x839] = u.y, u.x; e.go(0x1A414, a0=ptr(u.a))
    state = (j.active.first_slot+e.ram[0x830], e.ram[0x83A]*64+e.ram[0x83B]) if e.r[0] & 255 else None; q = Conqueror(j).unload(u, u.cell); seen['… '+('drops' if q else 'kept')] += 1; compare('drop its infantry', j, av, options=(q and (q[0].n, q[1]), state))
@test
def purchases(j):
    c = j.active; c.funds = rng.choice((500, 2500, 5000, 9000, 15000, 40000))
    for v in rng.sample(j.army(c), min(c.slots, rng.randrange(20))): v.y = 255
    open_up(j, 0, 0); aim_at(j); e.ram[:] = bytes(j.m); e.go(0x989A); j.m[0x9E00:0xA000] = bytes(e.ram[0x9E00:0xA000]); j.m[0x8E2] = 0; av = bytes(j.m); a = Buyer(j, without_land=bool(j.m[0x80D])); listing = [av[0x9E00+2*i] << 8 | av[0x9E01+2*i] for i in range(256)]
    compare_list = a.models == listing; e.ram[:] = av; e.go(0x207EE); l = a.buy(); compare('purchases', j, av, catalogue=(compare_list, True), budget=(a.budget, e.ram[0x85E]), alert=(a.alert, e.ram[0x85A])); seen['… units bought'] += len(l); KINDS.update(j.model(i).kind for i, _ in l); seen['… on alert'] += a.alert == 2
def single(j, u, distant, more=0):
    """u is the only one that can act; returns the starting memory."""
    u.acted = False; open_up(j, 0, distant); j.m[0x809] = more; aim_at(j)
    for w in j.army(j.active): w.acted = w.n != u.n
    return bytes(j.m)
@test
def long_range_fire(j):
    u, v = couple(j)
    if not u or u.carrying: return
    if rng.random() < .8: i, k = rng.choice(FAR); j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; [u.set_ammo(q, rng.randrange(5)) for q in range(4)]
    av = single(j, u, 0); e.ram[:] = av; pc = e.go(0x1B5BC); state = (e.ram[0x838]*64+e.ram[0x839], e.ram[0x930] << 8 | e.ram[0x931]) if e.ram[0x838] != 255 else None; q = Conqueror(j).shot(u); seen['… fires' if q else '… does not fire'] += 1
    compare('long-range fire', j, av, options=(q and (q[0].cell, q[1]), state if pc == 0x1B60A else 'did not act'))
@test
def withdrawal(j):
    u = in_play(j, lambda u: not u.aboard)
    if not u: return
    if rng.random() < .7 and u.model.strength > 3: u.strength = rng.randrange(1, 4)
    j.m[u.a+22] = 17 if rng.random() < .2 else 0; distant = rng.randrange(2); av = single(j, u, distant, rng.randrange(2)); ai = Conqueror(j); part = ai.must_withdraw(u, av[0x809])
    e.ram[:] = av; take(j, u); e.go(0x1EEC8); flagmap = bytes(e.ram[0x7000:0x8000]); e.ram[:] = av; pc = e.go(0x1E580); k = ai.best_cell(ai.refuges(u), flagmap, 17) if part else None; seen['… '+('left_over' if not part else 'without refuge' if k is None else 'withdraws')] += 1
    if part: j.m[u.a+22] = 17
    compare('withdrawal', j, av, part=(part, pc == 0x1E628), cell=(k, e.ram[0x838]*64+e.ram[0x839] if pc == 0x1E628 and e.ram[0x838] != 255 else None))
@test
def full(j):
    u = in_play(j, lambda u: not u.aboard)
    if not u: return
    if rng.random() < .4: u.fuel = rng.randrange(2*u.model.speed+1) & 255
    elif rng.random() < .7: u.fuel = u.model.fuel; [u.set_ammo(k, 0) for k in range(4)]
    if rng.random() < .4: near_a_truck(j, u)
    distant = rng.randrange(2); av = single(j, u, distant); ai = Conqueror(j); b = ai.short_of(u); e.ram[:] = av; take(j, u); e.go(0x1EEC8); flagmap = bytes(e.ram[0x7000:0x8000]); e.ram[:] = av; pc = e.go(0x1B8C6)
    k = ai.resupply(u, b, flagmap) if b else None; seen['… '+('no need' if not b else 'short of '+b+(', leaves' if k is not None else ', nothing'))] += 1; compare('resupply', j, av, need=(bool(b), pc == 0x1BB98), cell=(k, e.ram[0x838]*64+e.ram[0x839] if pc == 0x1BB98 and e.ram[0x838] != 255 else None))
def near_a_truck(j, u):
    v = in_play(j, lambda v: v.n != u.n and not v.aboard and not v.carrying)
    if v: i = rng.choice([i for i in range(690) if j.model(i).supplies and j.model(i).strength]); j.m[v.a+2], j.m[v.a+3] = i >> 8, i & 255; v.set_ammo(0, rng.randrange(3)); v.x, v.y = min(63, max(0, u.x+rng.randrange(-3, 4))), min(63, max(0, u.y+rng.randrange(-3, 4)))
FAR = [(i, k) for i in range(690) for k, a in enumerate(Model(rom, i).weapons) if a.type < 128 and a.reach > 1 and Model(rom, i).strength and any(a.effectiveness)]
for name, f in TESTS.items():
    if ONLY in name:
        for _ in range(N): f(status())
for k in seen: print(f'{k:28}{seen[k]:7}'+('' if k[0] == '…' else f'  mismatches {bad[k]}'))
if KINDS: print('kinds bought:', dict(sorted(KINDS.items())))
for k, x in exemple.items(): print(k, x)
sys.exit(bool(sum(bad.values())))
