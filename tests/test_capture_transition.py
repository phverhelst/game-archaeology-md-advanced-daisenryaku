"""Two rules checked in the game: capturing a town ($B3FA) and moving from one scenario to the next ($6488).
Usage: python3 tests/test_capture_transition.py ROM"""
import sys, os, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; be = lambda b: int.from_bytes(bytes(int(x) for x in b), 'big'); random.seed(3); P = 0xB000
U = [rom[0x2B1F2+34*i:0x2B1F2+34*i+34] for i in range(690)]; m.run(2460)
for k, w in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): m.tap(k, 4, w)
s = m.save(); inf = [i for i, u in enumerate(U) if u[25] & 1]; bonus = [0, 1, 2, 3, 5, 5, 5, 5, 5, 5]; bad = 0
for _ in range(1500):
    a, n, e, dmp = random.choice(inf), random.randrange(1, 11), random.randrange(251), random.randrange(1, 101)
    m.load(s); m.poke(P, 30, 30, a >> 8, a & 255, n, 50, 9, 9, 9, 9, 255, 255, 255, 255, e, 0); m.poke(0xA000+30*65, random.choice((8, 10, 11, 12, 13, 0x11, 0x13, 0x15))); m.poke(0xC900, *[dmp]*256)
    m.poke(0xCD0C, *(0xFFFFB000).to_bytes(4, 'big')); m.poke(0xCD10, *(0x2B1F2+34*a).to_bytes(4, 'big')); m.poke(0xCDD2, 1)
    pc, r, ram = m.call(0xB3FA, dict(a0=0xFFFFA000+30*65), stops=(0xB472,)); f = (m.seed & 0xFFFF) % 6 + 5 + bonus[U[a][9]//5]
    bad += pc != 0xB472 or (r[0] & 255, int(ram[P+14])) != (min(f*n, dmp), min(250, e+f))
print('captures: 1500, mismatches:', bad)
# moving on to scenario 1: one weakened veteran unit, one destroyed, one intact
m.load(s); m.poke(P+4, 4, 7); m.poke(P+14, 100); m.poke(P+48, 255); m.poke(0xCDC3, 0); m.poke(0xCC37, 1); before = m.ram()
pc, r, ram = m.call(0x6488, limit=600); u = lambda i: [int(x) for x in ram[P+24*i:P+24*i+16]]
income = be(ram[0xC800:0xC804]) - 10000
ok = u(0)[0] == 0xFE and u(0)[4] == 10 and u(0)[5] == U[be(ram[P+2:P+4])][12] and u(0)[14] == 100 and u(2)[0] == 255 and all(u(i)[0] in (0xFE, 0xFF) for i in range(12))
print('transition:', 'as expected' if ok else 'different', '; income added:', income); sys.exit(bool(bad or not ok))
