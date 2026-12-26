"""Bombing a town ($AEB8), shown or not, and the atomic bomb, rewritten then compared with the game.
Usage: python3 tests/test_bombing.py ROM [cases=1000]"""
import sys, os, random, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000; rom = m.rom; rng = random.Random(8); bad = collections.Counter(); seen = collections.Counter()
UNIT, ARM, RUIN, KIND = 0x2B1F2, 0x30D96, 0xAFFA, 0x19B7C; U = 0xB000
w = lambda b, a: int(b[a]) << 8 | int(b[a+1])
pokel = lambda a, v: m.poke(a, *v.to_bytes(4, 'big'))
arm = lambda i, j: ARM+14*w(rom, UNIT+34*i+0x1A+2*j)
BOMB = [(i, j) for i in range(690) for j in range(4) if rom[arm(i, j)+1] in (0x20, 0x21, 6) and rom[UNIT+34*i+0x12] & 15]
def rand(s): x = s*41 & 0xffffffff; lo, hi = x & 0xffff, x >> 16; return ((lo+hi) & 0xffff) << 16 | lo
def dist(x, y, X, Y): dx, dy = abs(2*x+(y & 1)-2*X-(Y & 1)), abs(y-Y); return dy if dy >= dx else (dx+dy)//2
m.run(2460); m.tap('start', 4, 120)
while m.ram()[0xCD39] != 2: m.run(9, 'down'); m.run(16)
m.tap('a', 6, 420); m.tap('a', 6, 320); m.tap('a', 6, 900)
pokel(0xCC10, 0xFFFFC800); m.poke(0xCC17, 0); m.poke(0xCC20, 0, 0, 64, 64); m.poke(0xA000, *[1]*4096); m.poke(0xCDD2, 1)
m.poke(0xC809, 2)
for i in range(256): m.poke(0xB000+24*i, 255)
S = m.save(); towns = [c for c in range(1, 69) if rom[RUIN+c] < 128 and rom[KIND+c] and rom[KIND+c] & 0x70 != 0x20 and rom[KIND+c] & 15 in (1, 6)]
for it in range(N):
    i, j = rng.choice(BOMB); a = arm(i, j); n, xp, hp, chip = rng.randrange(1, (rom[UNIT+34*i+0x12] & 15)+1), rng.randrange(251), rng.randrange(1, 121), rng.choice(towns); out = []
    others = [(rng.randrange(26, 36), rng.randrange(26, 36), rng.randrange(690)) for _ in range(12)]; seed = rng.randrange(1, 1 << 32).to_bytes(4, 'big')
    m.load(S); m.poke(0xA000+64*30+30, chip); m.poke(0xC900, hp); m.poke(0xC809+32*(rom[KIND+chip] & 15), 2)
    m.poke(U, 30, 30, i >> 8, i & 255, n, 30, 5, 5, 5, 5, 255, 255, 255, 255, xp, 0, 0, 0)
    for k, (y, x, v) in enumerate(others): m.poke(U+24*(k+1), y, x, v >> 8, v & 255, 5, 30, 5, 5, 5, 5, 255, 255, 255, 255, 0, 1, 0, 0)
    pokel(0xCD0C, 0xFFFF0000+U); pokel(0xCD10, UNIT+34*i); m.poke(0xCD86, 0, j); m.poke(0x20, *seed)
    r = m.call(0xAEB8, dict(a0=0xFFFFA000+64*30+30), stops=(0xC6B0,)); b = r[2]; s = m.seed; left = hp
    p = (rom[a+9] & 15)*10 + xp//10
    for _ in range(n*(rom[a+7] & 15)):
        s = rand(s); left = max(0, left-20) if (s & 0xffff) % 100 < p else left
    atom = rom[a+1] == 0x21; seen['atomic' if atom else 'V-1' if rom[UNIT+34*i+0x16] == 42 else 'bombs'] += 1
    if int(b[U+14]) != min(250, xp+(hp-left)//n): bad['experience'] += 1
    if r[0] != 0xC6B0 or int(b[0xC900]) != left: bad['durability'] += 1
    if not atom and int(b[0xA000+64*30+30]) != (rom[RUIN+chip] if not left else chip): bad['ruin'] += 1
    if not atom and (b[U] == 255) != (rom[UNIT+34*i+0x16] == 42): bad['V-1 lost'] += 1
    for k, (y, x, v) in enumerate(others):
        hit = atom and not rom[UNIT+34*v+0x19] & 0x12 and dist(x, y, 30, 30) <= n
        if (b[U+24*(k+1)] == 255) != hit: bad['victims'] += 1
    # the same bomb, scene shown then hidden ($B328)
    for hidden in 0, 1:
        m.load(S); m.poke(0xC900, hp); m.poke(U, 30, 30, i >> 8, i & 255, n); m.poke(0xCDD2, hidden); m.poke(0xC829, 2); m.poke(0x20, *seed)
        q = m.call(0xB328, dict(a6=0xFFFF0000+U, a4=a, a1=0xFFFFC900, d2=p & 0xff, d0=1))[2]; out.append((int(q[0xC900]), bytes(int(v) for v in q[0x20:0x24]), int(q[0xCDDB])))
    if out[0][:2] != out[1][:2] or (out[0][2], out[1][2]) != (0, 2): bad['shown or hidden'] += 1
print(N, 'cases;', dict(seen), '; mismatches:', dict(bad) or 0); sys.exit(bool(bad))
