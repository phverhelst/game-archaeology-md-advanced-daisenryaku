"""The passes of rules/passes.py against the game's: scores of the 4,096 cells, permitted cells, choice and first deed, on real positions scrambled.
Usage: python3 tests/test_passes.py ROM [cases=1000] [pass]"""
import os; os.environ['TRIALS'] = 'passes'
from trials import *
from passes import *
DEEDS = {0x1FA56: 'go', 0x1EF38: 'walk', 0x1FB18: 'attack a neighbour', 0xAE40: 'bomb', 0xBF24: 'works', 0xEDD4: 'merge', 0xE81C: 'remove', 0xE3C2: 'loadout', 0x204D0: 'stay', 0x1B0B4: 'advance', 0x1D5C0: 'by train'}
def kinds(*g): return lambda m: m.kind in g
carrier = lambda m: rom[0x2B1F2+34*m.i+16] << 8 | rom[0x2B1F2+34*m.i+17]
# name: (address, method, distant possible, second, which models to try)
PASSES = dict(remove_engineers=(0x1EA10, (0,), lambda m: m.engineers), remove_dry=(0x1EA66, (0,), lambda m: m.engineers or m.supplies == 1), remove_stranded=(0x1EACA, (0,), lambda m: not m.airborne), garrison=(0x1EC1C, (0,), lambda m: rom[0x1EE3E+m.kind]),
              loadout=(0x1DE92, (0,), kinds(0, 1, 2, 3, 4, 5, 7, 8, 11, 25, 32)), engineers=(0x1BF56, (0, 1), lambda m: m.engineers), bombing=(0x1C94A, (0, 1), kinds(11, 42, 43)), supplier_on_the_way=(0x1C62A, (0,), lambda m: m.supplies),
              release=(0x1D746, (0,), lambda m: carrier(m) & 0x7007 and not carrier(m) & 0xFF8), reconnaissance=(0x1D924, (1,), kinds(0, 1, 13, 14)), boarding=(0x1B136, (0, 1), lambda m: m.capture or rom[0x2B1F2+34*m.i+24] >> 5), pickup=(0x1B3B8, (0, 1), lambda m: carrier(m) & 0x7007 and not carrier(m) & 0xFF8),
              naval_landing=(0x1CE2C, (0, 1), lambda m: carrier(m) & 0x71F8 and m.supplier & 2), air_transport=(0x1CAB6, (0, 1), lambda m: m.airborne and carrier(m) & 0x7FFF), merging=(0x1C40E, (0,), lambda m: not m.single_piece), hold_line=(0x1E48C, (1,), kinds(29, 30, 31, 32)),
              invasion=(0x1DA42, (1,), lambda m: not rom[0x2B1F2+34*m.i+25] and not carrier(m) & 0xFF8), train=(0x1D43A, (1,), lambda m: carrier(m) & 7 and carrier(m) & 0x38 and not m.airborne and m.supplier & 1), follow_path=(0x1E7E8, (1,), lambda m: m.supplies & 1))
MODELS = {n: [i for i in range(690) if Model(rom, i).strength and p[2](Model(rom, i))] for n, p in PASSES.items()}
row = lambda j, y: min(j.m[0xCC23]-1, max(j.m[0xCC21], y))                     # stay on the battlefield: outside, the game's path computation reads other data
column = lambda j, x: min(j.m[0xCC22]-1, max(j.m[0xCC20], x))
def equip(j, u, i):
    """Gives u a model of the right kind, in a random state."""
    j.m[u.a+2], j.m[u.a+3] = i >> 8, i & 255; m = u.model; u.strength = rng.randrange(1, m.strength+1); u.fuel = rng.choice((m.fuel, rng.randrange(m.fuel+1), rng.randrange(m.speed+1)))
    if not any(a.ammo[u.loadout] for a in m.weapons): u.flags &= 0x9F
    for k, a in enumerate(m.weapons): u.set_ammo(k, rng.randrange(a.ammo[u.loadout]+1))
def load(j, u):
    """One to three passengers taken from the army."""
    f = [p for p in j.army(j.active) if p.in_play and p.n != u.n and not p.aboard and not p.carrying and rom[0x2B1F2+34*p.model.i+24] >> 5]; rng.shuffle(f)
    for k, p in enumerate(f[:rng.randrange(1, 4)]): j.m[u.a+10+k] = p.n-j.active.first_slot; p.aboard = True; p.x, p.y = u.x, u.y; u.carrying = True
def locate(j, u, name):
    c = j.active; itself = [k for k in range(4096) if j.kind(k) in (TOWN, AIRFIELD, CAPITAL, PORT) and j.nature(k) & 15 == c.i]; others = [k for k in range(4096) if j.kind(k) in (TOWN, CAPITAL) and j.nature(k) & 15 != c.i]; q = rng.random(); k = None
    if q < .35 and itself: k = rng.choice(itself)
    elif q < .55 and others: k = rng.choice(others)
    elif q < .7: k = row(j, c.y+rng.randrange(-6, 7))*64+column(j, c.x+rng.randrange(-6, 7))
    if k is not None: u.y, u.x = k >> 6, k & 63
    if name == 'hold_line' and rng.random() < .7: j.put(u.cell, rng.choice([v for v in range(69) if rom[0x2AB3A+12*v+1] in FORTS]))
def instance(name):
    adresse, fars, _ = PASSES[name]; j = status(); u = in_play(j, lambda u: not u.aboard and not u.carrying)
    if not u: return
    if rng.random() < .85: equip(j, u, rng.choice(MODELS[name]))
    if rng.random() < .8: locate(j, u, name)
    if carrier(u.model) and rng.random() < .6: load(j, u)
    m = j.m; c = j.active; distant = rng.choice(fars); second = rng.randrange(2); m[0xCC16] = rng.randrange(4)
    if rng.random() < .6: m[0xCDAA] = rng.randrange(2)
    m[0x800], m[0x802], m[0x803], m[0x820], m[0x821] = c.i, c.y, c.x, c.slots, c.allies; m[0x804:0x808] = m[c.a+4:c.a+8]; m[0x808], m[0x809], m[0x80A], m[0x85C] = distant, 0, 0, second; m[0x85A] = rng.randrange(3); m[0x858], m[0x859] = rng.randrange(64), rng.randrange(64)
    m[u.a+22] = rng.choice((0, 0, 5, 13)) if name in ('boarding', 'engineers') else 0
    if name == 'pickup':
        for v in j.army(c):
            if v.in_play and v.n != u.n and rng.random() < .5: m[v.a+22] = 5
    if name == 'merging':
        for v in j.army(c):
            if v.in_play and v.n != u.n and rng.random() < .3: m[v.a+2:v.a+4] = m[u.a+2:u.a+4]; v.strength = rng.randrange(1, max(2, u.model.strength+1))
        if (v := in_play(j, lambda v: v.n != u.n)) and rng.random() < .6: v.x, v.y = column(j, u.x+rng.randrange(-3, 4)), row(j, u.y+rng.randrange(-3, 4))
    if name == 'boarding':                                                      # an empty transport in reach
        t = in_play(j, lambda v: v.n != u.n and not v.aboard and not v.carrying); d = [i for i in MODELS['pickup'] if carrier(j.model(i)) & 0x7007]
        if t: equip(j, t, rng.choice(d)); t.strength, t.fuel = t.model.strength, t.model.fuel; t.x, t.y = column(j, u.x+rng.randrange(-3, 4)), row(j, u.y+rng.randrange(-3, 4))
        if t and rng.random() < .7: u.strength = min(u.strength, 5); m[u.a+22] = 5
    if name == 'release' and (towns := [k for k in range(4096) if j.kind(k) in (TOWN, CAPITAL, AIRFIELD) and j.nature(k) & 15 != c.i]):
        k = rng.choice(towns); u.y, u.x = k >> 6, k & 63; v = in_play(j, lambda v: v.n != u.n and not v.aboard and not v.carrying)
        for p in u.hold if rng.random() < .8 else (): p[1].y = 255
        if not any(p[1].in_play for p in u.hold): u.carrying = False
        if v: equip(j, v, rng.choice([i for i in MODELS['boarding'] if j.model(i).capture])); v.x, v.y = column(j, u.x+rng.randrange(-4, 5)), row(j, u.y+rng.randrange(-4, 5))
    if name == 'garrison' and rng.random() < .8:
        for _ in range(rng.randrange(1, 3)): j.put(row(j, u.y+rng.randrange(-3, 4))*64+column(j, u.x+rng.randrange(-3, 4)), CELL_CAPITAL+c.i)
    e.ram[:] = bytes(m); e.go(0x20462); m[0x868:0x86C] = bytes(e.ram[0x868:0x86C])
    for v in j.army(c): v.acted = v.n != u.n and not (name == 'release' and v.model.capture)
    w = in_play(j); choose(j, w); m[0xCD10:0xCD14] = long(0x2B1F2+34*w.model.i); before = bytes(m)
    ai = Strategy(j, catalogue=[0xFFFF]*256, second=second); ai.alert = m[0x85A]
    if not ai.target: return
    if name == 'invasion': ai.front = ai.front_zone()
    decided = getattr(ai, name)(u, distant) if ai.playable(u) else None
    # the game, stopped at each choice of cell then at the first deed
    e.ram[:] = before; pc = e.go(adresse); trace = []; first = None
    while pc != END:
        if pc == 0x1F36C: trace.append((e.ram[0x812], bytes(e.ram[0x3000:0x4000]), bytes(e.ram[0x7000:0x8000])))
        elif pc in DEEDS:
            cell = e.ram[0x838]*64+e.ram[0x839] if e.ram[0x838] != 255 else None; a = DEEDS[pc]
            if a not in ('advance', 'by train') or cell is not None: first = a, cell if a in ('go', 'walk', 'advance', 'by train') else None; break
        else: first = hex(pc), None; break
        pc = e.run(pc, (), 1 << 24)
    if decided and decided[0] == ('advance', None): decided = None                          # it does not move, but can still drop its gun
    d = decided and decided[0]; ours = d and (d[0], d[1] if d[0] in ('go', 'walk', 'advance', 'by train') else None); more = {}
    if first and first[0] == 'merge': more['target'] = (decided[-1][1].a if decided else None, int.from_bytes(bytes(e.ram[0xCD44:0xCD46]), 'big'))
    if ours and ours[0] == 'loadout': more['loadout'] = (d[1], e.ram[u.a+16] >> 5 & 3)
    if ours and ours[0] == 'works': more['works'] = (dict(reinforce=0, bridge=5, rebuild=7)[d[1]], e.r[0] & 255)
    if len(decided or ()) > 1 and decided[1][0] == 'merge' and first and first[0] == 'go': more['merging'] = (decided[1][2]+1, e.ram[0x86D])
    if name in ('boarding',) and first: more['order'] = (m[u.a+22], e.ram[u.a+22])
    seen[f'… {name}: '+(d[0] if d else 'nothing')] += 1; ai_trace = ai.trace; compare(name, j, before, passes=(len(ai_trace), len(trace)), roles=([t[0] for t in ai_trace], [t[0] for t in trace]), scores=(diff(ai_trace, trace, 1), []), flagmap=(diff(ai_trace, trace, 2), []), deed=(ours, first))
    for k, (a, b) in more.items():
        if a != b: bad[name] += 1; example.setdefault(name+' '+k, (a, b))
def diff(a, b, i): return [(n, k >> 6, k & 63, x[i][k], y[i][k]) for n, (x, y) in enumerate(zip(a, b)) for k in range(4096) if x[i][k] != y[i][k]][:6]
END = 0xFFFFFE
# only choices matter here: the state of the game is not compared, except for the randomness
import trials; trials.ZONES = (('randomness', 0x20, 0x24),)
if __name__ == '__main__':
    for name in PASSES:
        if ONLY in name:
            for _ in range(N): instance(name)
    for k in sorted(seen, key=lambda k: (k.replace('… ', ''), k)): print(f'{k:44}{seen[k]:7}'+('' if k[0] == '…' else f'  mismatches {bad[k]}'))
    for k, x in example.items(): print(k, x)
    sys.exit(bool(sum(bad.values())))
