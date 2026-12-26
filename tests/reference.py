"""Makes the game display the 690 "性能" sheets, compares the printed numbers with our reading of the table,
and saves the images built by the game (build/reference.json, read by tests/test_images.js).
Usage: python3 tests/reference.py ROM"""
import sys, os, json, ctypes
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; be = lambda b: int.from_bytes(b, 'big')
units = [rom[0x2B1F2+34*i:0x2B1F2+34*i+34] for i in range(690)]; weapon = lambda w: rom[0x30D96+14*w:0x30D96+14*w+14]
# from power-on to the map: STANDARD, first scenario, then cursor on the PzKw 35(t)
m.run(2460)
for k, w in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420), ('a', 320), ('b', 220)): m.tap(k, 4, w)
m.tap('right', 8, 70); m.tap('a', 8, 70)
for _ in range(5): m.tap('down', 8, 70)
start = m.save(); SLOT = 0x2B1F2 + 34*305
# the ROM as the emulator keeps it (bytes swapped within words), to slip each record in
sw = bytes(np.frombuffer(rom, 'u1').reshape(-1, 2)[:, ::-1].reshape(-1))
base = ctypes.addressof((ctypes.c_uint8*1).in_dll(m.l, 'ext')); blob = ctypes.string_at(base, 0x200000); base += blob.index(sw[0x100:0x140]) - 0x100
def put(o, data):
    for i, x in enumerate(data): ctypes.c_uint8.from_address(base+((o+i) ^ 1)).value = x
m.brk(0x83AC, 0x82C0, 0xF4D0, 0xF4E6); same = 0; bad = []; pics = {}
for i, r in enumerate(units):
    m.load(start); put(SLOT, r); m.l.tr_clear(); m.trace(1); m.run(8, 'a'); m.run(150); m.trace(0); g = m.regs()
    at = lambda pc: [int(x[1]) & 0xFFFF for x in g if x[16] == pc]
    want = [r[18] & 15, r[8], r[12], r[9], r[10], r[18] >> 4]; ww = []
    for k in range(4):
        x = weapon(be(r[26+2*k:28+2*k])); d = x[9] >> 4; ww += [*x[2:7], d, (x[9] & 15)*(10 if d > 1 else 1), x[10]]
    if at(0x83AC) == want and at(0x82C0)[:32] == ww: same += 1
    else: bad.append(i)
    key = r[20:22].hex(); b = [x for x in g if x[16] == 0xF4D0]
    if key not in pics and b and any(x[16] == 0xF4E6 for x in g):
        w, h = int(b[0][1]) & 0xFFFF, int(b[0][2]) & 0xFFFF; a = m.ram()
        pics[key] = dict(unit=i, w=w, h=h, px=bytes(a[0x4500:0x4500+w*h*32]).hex(), pal=bytes(a[0x360:0x380]).hex())
json.dump(pics, open(os.path.join(BUILD, 'reference.json'), 'w'))
print('identical sheets: %d out of 690; mismatches: %s; images saved: %d' % (same, bad, len(pics)))
