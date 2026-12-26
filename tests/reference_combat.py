"""Makes the game play randomly drawn fights and records everything: units, weapons, strengths, experience, terrains, weather, distance,
state of the random generator, survivors and experience. Writes build/fights.json, read by tests/test_combat.js.
Usage: python3 tests/reference_combat.py ROM [number]"""
import sys, os, json, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; be = lambda b: int.from_bytes(b, 'big'); random.seed(7)
U = [rom[0x2B1F2+34*i:0x2B1F2+34*i+34] for i in range(690)]; W = lambda w: rom[0x30D96+14*w:0x30D96+14*w+14]
m.run(2460)
for k, w in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): m.tap(k, 4, w)
s = m.save(); P = 0xB000; out = []
def dist(x, y, u, v): a, b = 2*x + (y & 1), 2*u + (v & 1); dx, dy = abs(a-b), abs(y-v); return dy if dy >= dx else (dx+dy)//2     # $F53A
while len(out) < (int(sys.argv[2]) if len(sys.argv) > 2 else 5000):
    a, t = random.randrange(690), random.randrange(690); arms = [i for i in range(4) if be(U[a][26+2*i:28+2*i])]
    if not arms: continue
    wi = random.choice(arms); w = be(U[a][26+2*wi:28+2*wi]); rg = W(w)[9] >> 4; sky = random.choice((0, 0, 0, 0, 1, 2, 3, 4, 5))
    if (sky and (U[a][25] ^ U[t][25]) & 2) or (sky in (3, 5) and (U[a][25] & 2 or 0x25 <= U[a][22] < 0x2A)): continue                 # attack forbidden
    x, y, d = 31, 30, 1
    if rg > 1:
        x, y = 30 + random.randrange(-4, 5), 30 + random.randrange(-4, 5); d = dist(30, 30, x, y)
        if not 2 <= d <= rg: continue
    ea, et, na, nt = random.randrange(251), random.randrange(251), random.randrange(1, 11), random.randrange(1, 11); it, ct = random.randrange(1, 69), random.randrange(1, 69)
    ammo = [W(be(U[t][26+2*i:28+2*i]))[10] for i in range(4)]; cell = lambda yy, xx, ty, n, am, e, side: [yy, xx, ty >> 8, ty & 255, n, 50] + am + [255]*4 + [e, side] + [0]*8
    m.load(s); m.poke(P, *cell(30, 30, a, na, [9]*4, ea, 0), *cell(y, x, t, nt, ammo, et, 2))
    for u in range(2, 256): m.poke(P+24*u, 255)
    m.poke(0xA000+30*64+30, it); m.poke(0xA000+y*64+x, ct); m.poke(0xCDAA, sky); m.poke(0xCDAB, 0)
    for q, v in ((0xCD0C, 0xFFFFB000), (0xCD42, 0xFFFFB018), (0xCD10, 0x2B1F2+34*a), (0xCD8A, 0x2B1F2+34*t), (0xCD82, 0x30D96+14*w)): m.poke(q, *v.to_bytes(4, 'big'))
    m.poke(0xCD86, 0, wi); m.poke(0xCC19, 2); m.poke(0xCC1E, 0); m.poke(0xCDD2, 0); m.poke(0x20, *random.randrange(1, 1 << 32).to_bytes(4, 'big'))
    pc, r, ram = m.call(0xD6B2, stops=(0xD992, 0xDB0A)); T = lambda c: rom[0x2B18E + rom[0x2AB3A+12*c+1]]
    out.append(dict(a=a, t=t, wa=wi, na=na, nt=nt, ea=ea, et=et, ga=T(it), gt=T(ct), sky=sky, dist=d, seed=m.seed, missed=pc == 0xDB0A, res=[int(ram[q]) for q in (0xD066, 0xD086, P+14, P+38, 0xD063, 0xD083)]))
json.dump(out, open(os.path.join(BUILD, 'fights.json'), 'w')); print(len(out), 'fights played')
