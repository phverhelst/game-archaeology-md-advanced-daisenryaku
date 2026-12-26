"""Shared by tests/test_ruleset.py and tests/test_ai.py: the engine with more stops, real positions scrambled, and the comparison."""
import sys, os, random, collections, hashlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', d) for d in ('engine', 'rules')]
import translate
from match import Match
from ruleset import *
R = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000; ONLY = sys.argv[3] if len(sys.argv) > 3 else ''; rng = random.Random(3)
ENTRIES = (0x1B5BC, 0x1E580, 0x1B8C6, 0x207EE, 0x989A, 0x22BD2, 0x1A414, 0x19FC8, 0x1A02E, 0x1ABE6, 0x1AC78, 0x1ADE6, 0x1FFBA, 0x1FB18, 0x1F36C, 0x1EE6E, 0x1EEC8, 0x1FAD0, 0x20462, 0x11652, 0x193E2, 0xAD92, 0xAA2A, 0x899A, 0x8E26, 0xC092, 0xC10A, 0xC246, 0xBFC6, 0xB236, 0xD6B2, 0xBD7A, 0xB062, 0x105A4, 0x101A8, 0xE686, 0xE3C2, 0xEDD4, 0xBF24, 0xB88C, 0x11498, 0x11518, 0x1159C, 0x12776, 0x126E4)
HALTS = (0x1B60A, 0x1E628, 0x1BB98, 0x1AFF2, 0x1A37E, 0xD15A, 0xD14C, 0xD13E, 0xD1A0, 0xD192, 0xD73C, 0xDB46, 0xAEB8, 0xB2C2, 0xB730, 0xB99A, 0xC0D2, 0x8E98)
# tests/test_passes.py stops elsewhere: when a cell is chosen, then at the first deed. Each set of stops has its own library
NAME = os.environ.get('TRIALS', 'trials')
if NAME == 'passes': ENTRIES = (0x20462, 0x1EA10, 0x1EA66, 0x1EACA, 0x1EC1C, 0x1DE92, 0x1BF56, 0x1C94A, 0x1C62A, 0x1D746, 0x1D924, 0x1B136, 0x1B3B8, 0x1CE2C, 0x1CAB6, 0x1C40E, 0x1E48C, 0x1DA42, 0x1D43A, 0x1E7E8); HALTS = (0x1F36C, 0x1FA56, 0x1EF38, 0xAE40, 0xBF24, 0xEDD4, 0xE81C, 0xE3C2, 0x204D0, 0x1B0B4, 0x1D5C0)
class Trial(Match):
    def go(self, pc, **regs):
        for k, v in regs.items(): self.r[(8 if k[0] == 'a' else 0)+int(k[1])] = v & 0xFFFFFFFF
        self.r[15] = 0xFFFFFEFC; self.ram[0xFEFC:0xFF00] = [0, 0xFF, 0xFF, 0xFE]; return self.run(pc, (), 1 << 24)
so = os.path.join(translate.BUILD, NAME+'.so'); key = hashlib.sha256(b''.join(open(f, 'rb').read() for f in (R, translate.__file__, os.path.join(H, '..', 'explorer', 'code.js')))+repr((ENTRIES, HALTS)).encode()).hexdigest()
if not (os.path.exists(so) and os.path.exists(so+'.key') and open(so+'.key').read() == key): translate.main(R, NAME, entries=ENTRIES, halts=HALTS); open(so+'.key', 'w').write(key)
e = Trial(R, so); rom = e.rom; ptr = lambda a: 0xFFFF0000 | a; long = lambda v: (v & 0xFFFFFFFF).to_bytes(4, 'big')
# real positions: each scenario after a few turns
POS = []; game = Match(R)                                                     # ordinary engine: the trial stops would cut the turns
for sc in range(43):
    try:
        pc = game.begin(sc, seed=sc+1)
        for t in range(9):
            if pc == 0xB730: break
            if t in (0, 4, 8): POS.append(bytes(game.ram))
            pc = game.step(pc)
    except RuntimeError as x: print('scenario', sc, x)
print(len(POS), 'starting positions')
def status():
    """A real position, scrambled: side, weather, ground, funds, strengths, reserves, fog."""
    j = State(rom, bytearray(rng.choice(POS))); m = j.m; alive = [i for i in range(8) if j.side(i).team]; i = rng.choice(alive); m[0xCC17] = i; m[0xCC10:0xCC14] = long(ptr(SIDES+32*i))
    m[0xCDAA], m[0xCDAB], m[0xCC27] = rng.randrange(6), rng.randrange(6), rng.randrange(4); m[0x20:0x24] = long(rng.randrange(1, 1 << 32)); m[0xCDD2] = rng.randrange(2); m[0xCDC5] = 0
    for u in j.units():
        if not u.in_play: continue
        f = u.model; u.strength = rng.randrange(1, f.strength+1) if f.strength else 1; u.acted, u.supplied = rng.random() < .3, rng.random() < .2
        u.fuel = rng.choice((0, f.fuel, rng.randrange(f.fuel+1))); u.experience = rng.randrange(251)
        for k, a in enumerate(f.weapons): u.set_ammo(k, rng.randrange(a.ammo[u.loadout]+1))
    j.active.funds = rng.choice((0, 9, 99, 450, 5000, rng.randrange(60000))); return j
def bring_closer(j, u, v):
    """Puts v on a cell next to u (or on the same row, at the edge)."""
    dx, dy = rng.choice(j.neighbours[u.y & 1]); v.x, v.y = min(63, max(0, u.x+dx)), min(63, max(0, u.y+dy)); j.carry_along(v)
def choose(j, u, k=None):
    m = j.m; m[0xCD0C:0xCD10] = long(ptr(u.a)); m[0xCD10:0xCD14] = long(0x2B1F2+34*u.model.i); m[0xD000:0xD018] = m[u.a:u.a+24]
    if k is not None: m[0xCD86:0xCD88] = bytes((0, k)); m[0xCD82:0xCD86] = long(0x30D96+14*u.model.weapons[k].i)
ZONES = (('randomness', 0x20, 0x24), ('gamemap', 0xA000, 0xB000), ('units', 0xB000, 0xC800), ('sides', 0xC800, 0xC900), ('durability', 0xC900, 0xCA00))
bad = collections.Counter(); seen = collections.Counter(); exemple = {}
def compare(name, j, before, **more):
    """j.m: our result; e.ram: the game's."""
    seen[name] += 1; r = bytes(e.ram); diff = [z for z, a, b in ZONES if not equal(z, j.m, r, a, b)]+[k for k, (x, y) in more.items() if x != y]
    if diff: bad[name] += 1; exemple.setdefault(name, (diff, {k: v for k, v in more.items() if v[0] != v[1]}, [(hex(a), before[a], j.m[a], r[a]) for _, lo, hi in ZONES for a in range(lo, hi) if j.m[a] != r[a] and not (lo == 0xB000 and ((a-lo) % 24 in (0, 16) and (j.m[a] ^ r[a]) == 128 or j.m[a-(a-lo) % 24] == 255 == r[a-(a-lo) % 24]))][:8], j.m[0xCC17]))
def equal(z, x, r, a, b):
    if z != 'units': return x[a:b] == r[a:b]
    # a unit that has disappeared only keeps its absence; the "hidden" bit is refreshed at each action and tested separately
    for n in range(a, b, 24):
        if (x[n] == 255) != (r[n] == 255): return False
        if x[n] < 255 and (x[n] & 127, x[n+1:n+16], x[n+16] & 127, x[n+17:n+24]) != (r[n] & 127, r[n+1:n+16], r[n+16] & 127, r[n+17:n+24]): return False
    return True
def play(j, pc, **regs):
    before = bytes(j.m); e.ram[:] = before; return before, e.go(pc, **regs)
def in_play(j, f=lambda u: True, c=None):
    l = [u for u in j.army(c or j.active) if u.in_play and f(u)]; return rng.choice(l) if l else None
BEARERS = [i for i in range(690) if (rom[0x2B1F2+34*i+16] | rom[0x2B1F2+34*i+17]) and Model(rom, i).strength]
