"""A surrounded capital moves out ($899A, $B56A). Each case is played by the game, then compared with the rule. Usage: python3 tests/test_capital.py ROM [cases]"""
import sys, os, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; random.seed(4); m.run(2460); N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
for k, n in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): m.tap(k, 4, n)
s = m.save(); T = rom[0x19B7C:0x19B7C+128]
def dist(y, x, v, u): q = (x-(y-(y & 1))//2)-(u-(v-(v & 1))//2); r = y-v; return max(abs(q), abs(r), abs(q+r))
bad = moved = 0
for _ in range(N):
    m.load(s); me = random.randrange(8); cy, cx = random.randrange(5, 59), random.randrange(5, 59); m.poke(0xA000, *[0]*4096); m.poke(0xB000, *[255, 0, 0, 0, 0, 0, 0, 0]*768)
    city = [t for t in range(128) if T[t] == 0xA0+me]; V = [(random.randrange(64), random.randrange(64)) for _ in range(random.randrange(6))] if city else []
    for y, x in V: m.poke(0xA000+64*y+x, city[0])
    foe = (me+1) % 8; n = 0
    for i in range(random.randrange(40)):
        y, x = cy+random.randrange(-4, 5), cx+random.randrange(-4, 5); side = random.choice((foe, foe, foe, me)); m.poke(0xB000+24*i, y, x, 0, 0); m.poke(0xB000+24*i+15, side); n += side == foe and dist(y, x, cy, cx) < 5
    m.poke(0xC800+32*me+11, 1 << me, cy, cx); m.poke(0xCC10, 255, 255, 0xC8, 32*me); m.poke(0xCC17, me)
    pc, r, ram = m.call(0x899A, stops=(0x89F8,)); want = (cy, cx)
    V = sorted({(y, x) for y, x in V if (y, x) != (cy, cx)})
    if (m.seed >> 16) % 10 < n-5 and V: want = min(V, key=lambda p: dist(*p, cy, cx)); moved += 1
    got = tuple(int(v) for v in ram[0xC800+32*me+12:0xC800+32*me+14]); bad += pc != 0x89F8 or got != want
# taking a capital ($B3FA): the side only falls if it has no capital town left; otherwise it settles in another one
wrong = 0; inf = next(i for i in range(690) if rom[0x2B1F2+34*i+25] & 1); K = [(seat, spare) for seat in (0, 1) for spare in (0, 1)]
for seat, spare in K*10:
    m.load(s); m.poke(0xA000, *[0]*4096); m.poke(0xA000+64*30+30, 0x1B); m.poke(0xC900, *[3]*256); there = (30, 30) if seat else (40, 41)
    if spare: m.poke(0xA000+64*40+41, 0x1B)
    m.poke(0xC820+9, 2, 0, 2, *there); m.poke(0xB000, 30, 30, inf >> 8, inf & 255, 10, 50, 9, 9, 9, 9, 255, 255, 255, 255, 0, 0)
    m.poke(0xCD0C, 255, 255, 0xB0, 0); m.poke(0xCD10, *(0x2B1F2+34*inf).to_bytes(4, 'big')); m.poke(0xCDD2, 1); m.poke(0xCC17, 0); m.poke(0xCC10, 255, 255, 0xC8, 0)
    pc, r, ram = m.call(0xB3FA, dict(a0=0xFFFFA000+30*64+30), stops=(0xB4F8, 0xB616)); wrong += pc != (0xB4F8 if spare else 0xB616) or bool(spare) and tuple(map(int, ram[0xC82C:0xC82E])) != (40, 41)
print('capitals taken: 40 cases, mismatches:', wrong)
print('surrounded capitals:', N, 'cases,', moved, 'moves, mismatches:', bad); sys.exit(bool(bad or wrong))
