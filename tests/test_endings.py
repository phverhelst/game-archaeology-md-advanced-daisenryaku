"""Plays both endings ($151E) in the emulator, keeps the photos on screen, then runs tests/test_endings.js.
Usage: python3 tests/test_endings.py ROM"""
import sys, os, json, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
D = os.path.join(BUILD, 'endings'); os.makedirs(D, exist_ok=True); m = MD(sys.argv[1])
def keep(name):
    p = m.pic.astype(int); json.dump([f'{a},{b},{c}' for a, b, c in zip((p >> 13 & 7).ravel(), (p >> 8 & 7).ravel(), (p >> 2 & 7).ravel())], open(os.path.join(D, name+'.json'), 'w'))
m.run(2460); m.tap('start', 4, 120); m.tap('up', 4, 30); departure = m.save()
for d0, name in ((1, 'ending0'), (0, 'ending1')):
    m.load(departure); m.trace(1); m.detour(0x5AC6, 0x151E, d0); m.run(2); m.trace(0); m.run(185); keep(name)
m.run(1100); m.tap('start', 4, 400); m.tap('start', 4, 20)
m.brk(0x1A70); m.l.tr_clear(); m.trace(1)
for _ in range(400):
    m.run(1)
    if len(m.regs()): break
m.trace(0); keep('portrait'); sys.exit(subprocess.run(['node', os.path.join(H, 'test_endings.js'), sys.argv[1], D]).returncode)
