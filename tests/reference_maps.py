"""Loads the 44 scenarios in the game, records the map, the units and the screen, then triggers the three outcomes
(victory within the decisive limit, later victory, time over) and notes the scenario requested next.
Writes build/maps.json, read by tests/test_maps.js. Usage: python3 tests/reference_maps.py ROM"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); m.run(2460)
for k, w in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220)): m.tap(k, 4, w)
menu = m.save(); out = []
def start(n):
    m.load(menu); m.trace(1); m.detour(0x6460, 0x6460, n); m.tap('a', 4, 900); m.trace(0); loaded = m.save()   # the list returns scenario n
    for hold in (4, 5, 6, 3, 8, 2, 7):                                   # "開始": how long the button must be held varies with the game's load
        m.load(loaded); m.tap('up', hold, 60); m.tap('a', 8, 1500); m.tap('a', 8, 900)
        for _ in range(4):
            a = m.ram(); cell = 0x9000 + (int(a[0xCD21]) % 12)*256 + (int(a[0xCD20])*6 & 127)
            if a[0xCC37] == n and a[0xCD20] and 0x3C <= (int(a[cell]) << 4 | int(a[cell+1]) >> 4) & 0x7F <= 0x5F: return
            m.tap('a', 8, 600)
    raise SystemExit('scenario %d: the map does not open' % n)
for n in range(44):
    start(n); a = m.ram(); s = m.save(); hx = lambda lo, hi: bytes(a[lo:hi]).hex(); go = []
    for early, pc in ((5, 0xB6CA), (0, 0xB6CA), (0, 0x8D64)):            # $B6CA: capital taken; $8D64: last turn over
        m.load(s); m.poke(0xCC2F, early); m.poke(0xCC39, 0); m.brk(0x8D20); m.l.tr_clear(); m.trace(1); m.detour(0x5AC6, pc)
        for _ in range(10):
            m.run(30)
            if len(m.regs()): break
            m.tap('a', 4, 20)
        g = m.regs(); m.trace(0); go.append(int(g[0][0]) & 255 if len(g) else None)
    out.append(dict(map=hx(0xA000, 0xB000), units=hx(0xB000, 0xC800), armies=hx(0xC800, 0xC900), pa=hx(0x8000, 0x9000), pb=hx(0x9000, 0xA000), cx=int(a[0xCD20]), cy=int(a[0xCD21]), ground=int(a[0xCDAB]), go=go))
json.dump(out, open(os.path.join(BUILD, 'maps.json'), 'w')); print('44 scenarios recorded')
