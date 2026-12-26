"""Hidden editor, played with the pad: map, sides, units, save, resume. Usage: python3 tests/test_editor.py ROM"""
import sys, os, ctypes as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); r = lambda a: int(m.ram()[a]); ok = {}
def until(done, act, n=200):
    for _ in range(n):
        if done(): return
        act()
    m.shot('/tmp/editor.png'); import traceback; traceback.print_stack(limit=4); raise SystemExit('stuck: see /tmp/editor.png')
m.l.retro_get_memory_data.restype = C.c_void_p
sram = np.frombuffer((C.c_uint8*0x10000).from_address(m.l.retro_get_memory_data(0)), 'u1')
state = lambda: [r(0xC809+32*k) for k in range(8)]
base = lambda k: int.from_bytes(m.ram()[0xC806+32*k:0xC808+32*k].tobytes(), 'big')
units = lambda: {i: m.ram()[0xB000+24*i:0xB004+24*i].tobytes() for i in range(256) if r(0xB000+24*i) < 0xFE}
cur = lambda: (r(0xCD20)+r(0xCD1E), r(0xCD21)+r(0xCD1F))
def push(key, *at):                                                          # the menus read the pad every 6 to 10 frames: hold until it takes effect
    v = [r(a) for a in at]
    for _ in range(14):
        m.run(1, key)
        if [r(a) for a in at] != v: break
    m.run(16)
def goto(line, col=None):
    y, x = lambda: r(0xCD39)+r(0xCD3B), lambda: r(0xCD38)
    until(lambda: y() == line, lambda: push('down' if y() < line else 'up', 0xCD39, 0xCD3B), 60)
    if col is not None: until(lambda: x() == col, lambda: push('right' if x() < col else 'left', 0xCD38), 60)
def go(x, y):
    def step(): a, b = cur(); m.tap('right' if a < x else 'left' if a > x else 'down' if b < y else 'up', 3, 12)
    until(lambda: cur() == (x, y), step)
def put(t): m.poke(0xCD70, t); push('a', 0xA000+64*cur()[1]+cur()[0])                           # terrain chosen and placed with the pad
def side(k):
    until(lambda: (r(0xCDE6), r(0xCC17)) == (2, k), lambda: m.tap('start', 4, 300), 12)
def make(down=0, right=0):
    m.tap('a', 4, 60); m.tap('a', 4, 200)
    goto(down, right)
    m.tap('a', 4, 150)
def general():
    until(lambda: r(0xCD74) == 5 and r(0xCD41) == 0xE, lambda: m.tap('c', 4, 160), 6)
def record(): general(); m.tap('c', 4, 200); goto(0); m.tap('a', 4, 400)
def settings(): general(); goto(0); m.tap('a', 4, 200)

boot = m.save()
m.run(2460); m.tap('start', 4, 120); m.tap('right', 4, 25); m.tap('left', 4, 25)
goto(2); m.tap('a', 6, 420); std = m.save()
goto(7)
m.tap('a', 6, 900); m.tap('b', 6, 150)
R = m.ram(); ok['empty map, eight players, 8 x 32 units'] = set(R[0xA000:0xB000]) == {1} and state() == [1]*8 and [r(0xC808+32*k) for k in range(8)] == [32]*8
go(8, 16); put(26); go(14, 16); put(27); go(12, 16); put(26)
ok['the headquarters is the last capital placed'] = (r(0xC80D), r(0xC80C)) == (12, 16) and r(0xA000+64*16+8) == 26
general(); m.tap('c', 4, 200); goto(2); m.tap('a', 4, 200)
for k in range(1, 8):
    goto(k)
    until(lambda: r(0xC809+32*k) == (2 if k == 1 else 0), lambda: push('a', 0xC809+32*k), 6)
ok['USER, COM, NOT'] = state() == [1, 2] + [0]*6; m.tap('b', 4, 250)
side(0); go(9, 16); T = m.save(); bad = []
for down, right in ((0, 0), (2, 2)):
    for t in range(68):
        m.load(T); m.poke(0xA000+64*16+9, t); make(down, right)
        if len(units()) != 1: bad.append(t)
ok['plane and tank placed on all 68 terrains'] = not bad
m.load(T); make(); side(1); go(13, 16); make(1); side(0); E = m.save(); made = units()
sram[:] = 255; record(); m.tap('a', 4, 250); m.tap('a', 4, 250); m.tap('a', 4, 400); saved = sram.copy(); ok['saved'] = (saved != 255).any()
# resuming in the editor, after clearing the memory
m.load(E); sram[:] = saved
for i in range(256): m.poke(0xB000+24*i, 255)
record(); goto(1); m.tap('a', 6, 250); m.tap('a', 6, 250); goto(1); m.tap('a', 6, 900)
ok["reloaded in the editor"] = r(0xCDE6) != 0 and units() == made
# console switched back on, CONTINUE
m.load(boot); sram[:] = saved
m.run(2460); m.tap('start', 4, 120); m.tap('a', 4, 300); m.tap('a', 4, 900)
ok['CONTINUE: a real game'] = r(0xCDE6) == 0 and set(made) <= set(units()) and state()[:3] == [1, 2, 0]
sram[:] = 255
# quota pitfalls
def setn(k, v):
    goto(k, 9)
    until(lambda: r(0xC808+32*k) == v, lambda: push('a', 0xC808+32*k))
m.load(E); settings(); setn(0, 40); m.tap('b', 4, 250)
ok['quota changed afterwards: B2\'s units go to B1'] = base(0) + 24*40 == base(1) > 0xB000 + 24*32 and 32 in units()
m.load(E)
for i in range(256): m.poke(0xB000+24*i, 255)
for k in range(8): m.poke(0xC809+32*k, 1)
settings()
for k in range(8): setn(k, 64)
m.tap('b', 4, 250); ok['8 x 64: B1 and G1 have the same army'] = base(0) == base(4) and base(3) == base(7)
# 開発表 table: C moves to the next model there, without looking at the date ($FACA)
def model(k): return int.from_bytes(m.ram()[0x9E00+8*k:0x9E02+8*k].tobytes(), 'big')
def shown(i): return 0x2B1F2 + 0x22*i
m.load(E); general(); goto(5); m.tap('a', 6, 250); seen = {model(0)}
for _ in range(12): push('c', 0x9E00, 0x9E01); seen.add(model(0))
date = lambda i: m.rom[0x280EC+12*i+4]
print('fighters obtained:', len(seen), ' years:', sorted({1900+date(i) for i in seen}));
ok['models not yet out obtained in 開発表'] = any(date(i) > 39 for i in seen)
# scenario from the game
m.load(std); m.tap('a', 4, 320); m.tap('a', 4, 900)
goto(7)
m.tap('a', 4, 1000); ok["scenario of the game opened in the editor"] = r(0xCDE6) == 1 and len(units()) == 12
for k, v in ok.items(): print('ok ' if v else 'NON', k)
sys.exit(not all(ok.values()))
