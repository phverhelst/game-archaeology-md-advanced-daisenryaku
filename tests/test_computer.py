"""Rules of the computer: distance ($1FAA6), objective ($20462), value of a target ($1ADE6), alert and budget ($22A3C, $22B36).
Each rule is rewritten here and compared with the game on randomly drawn situations. Usage: python3 tests/test_computer.py ROM"""
import sys, os, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; w = lambda a: rom[a] << 8 | rom[a+1]; random.seed(11); m.run(2460)
for k, n in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): m.tap(k, 4, n)
s = m.save(); U = [rom[0x2B1F2+34*i:0x2B1F2+34*i+34] for i in range(690)]; R = lambda a: 0xFFFF0000 + a; N = int(sys.argv[2]) if len(sys.argv) > 2 else 400
def dist(y, x, v, u): q = (x-(y-(y & 1))//2)-(u-(v-(v & 1))//2); r = y-v; return max(abs(q), abs(r), abs(q+r))
m.cls = {}   # kind of each cell (town, airfield…), table $22C8C
bad = dict(distance=0, objective=0, worth=0, budget=0, tally=0); n = dict(bad)
for _ in range(N):
    p = [random.randrange(64) for _ in range(4)]; m.load(s); _, r, _ = m.call(0x1FAA6, dict(d2=p[0], d1=p[1], d4=p[2], d3=p[3]))
    n['distance'] += 1; bad['distance'] += (r[0] & 255) != dist(*p)
    # objective: the nearest enemy capital; when equal, the last side in the list
    me = random.randrange(8); C = [(random.randrange(3), 1 << random.randrange(3), random.randrange(64), random.randrange(64)) for _ in range(8)]; m.load(s)
    for i, (team, ally, y, x) in enumerate(C): m.poke(0xC800+32*i+9, team); m.poke(0xC800+32*i+11, ally, y, x)
    m.poke(0x0800, me, 0, C[me][2], C[me][3]); m.poke(0x0821, C[me][1]); _, r, ram = m.call(0x20462)
    best, k = 255, 0
    for i, (team, ally, y, x) in enumerate(C):
        if team and not ally & C[me][1] and dist(C[me][2], C[me][3], y, x) <= best: best, k = dist(C[me][2], C[me][3], y, x), i
    n['objective'] += 1; bad['objective'] += int(ram[0x868]) != k or tuple(map(int, ram[0x86A:0x86C])) != C[k][2:]
    # value of a target
    m.load(s); u = random.randrange(690); f = U[u]; cy, cx = random.randrange(64), random.randrange(64)
    y, x = (min(63, max(0, c+random.randrange(-9, 10))) for c in (cy, cx)); load, em, am, risk = random.randrange(2), random.randrange(4), random.randrange(3), random.randrange(2); t = random.choice((1, 5, 8, 10, 11, 0x15, 0x20, 0x2C))
    m.poke(0xB000, y, x, u >> 8, u & 255, 5 | load << 5, 40, am, 1, 1, 0, 255, 255, 255, 255, 0, 1, em << 5); m.poke(0xA000+64*y+x, t); m.poke(0x1000+64*y+x, risk); m.poke(0x0802, cy, cx); m.poke(0xCDAB, 0)
    _, r, ram = m.call(0x1ADE6, dict(a0=R(0xB000), a6=0x2B1F2+34*u)); a = 0x30D96+14*w(0x2B1F2+34*u+26)
    if t not in m.cls: m.load(s); m.poke(0xA000+64*y+x, t); _, q, _ = m.call(0x20214, dict(d1=x, d2=y)); m.cls[t] = rom[0x22C8C+(q[0] & 255)] & 15
    d = dist(cy, cx, y, x); v = 0
    if d < 16: v = (16-d)*10 + (10 if d < 2 or d < 6 and m.cls[t] < 8 else 0)
    if load: v += 40
    if f[25] & 1: v += 40 if risk else 10
    # the game reads the loadout in the record ($10,A6) instead of the unit ($10,A0): for a plane it is always the first one
    if am and rom[a+10+(f[16] >> 5 & 3)] and not any(rom[a+2:a+7]) and rom[a+9] & 15: v += 45
    if (f[16] << 8 | f[17]) & 0x71F8 and f[24] & 8: v += 25
    n['worth'] += 1; bad['worth'] += int(ram[0x830]) != v & 255
    # budget: 0 rich, 1 average, 2 poor one time in two
    g = random.choice((0, 2999, 3000, 7999, 8000, random.randrange(65536))); m.load(s); c = 0xC800; m.poke(0xCC10, 255, 255, 0xC8, 0); m.poke(c, 0, 0, g >> 8, g & 255); _, r, ram = m.call(0x22B36)
    n['budget'] += 1; bad['budget'] += int(ram[0x85E]) not in ((0,) if g >= 8000 else (1,) if g >= 3000 else (1, 2))
    # count of the units of a type
    m.load(s); q = random.randrange(20); T = [(random.choice((3, 0xFE, 0xFF)), random.randrange(690)) for _ in range(q)]; kind = random.choice([U[b][22] for _, b in T] or [15])
    for i, (yy, b) in enumerate(T): m.poke(0xB000+24*i, yy, 1, b >> 8, b & 255)
    m.poke(0x0804, 255, 255, 0xB0, 0); m.poke(0x0820, max(q, 1)); 
    if not q: m.poke(0xB000, 255)
    _, r, _ = m.call(0x229BC, dict(d0=kind)); n['tally'] += 1; bad['tally'] += (r[1] & 255) != sum(yy < 0xFE and U[b][22] == kind for yy, b in T)
for k in bad: print(k, ':', n[k], 'cases, mismatches:', bad[k])
sys.exit(any(bad.values()))
