"""Two emulated consoles linked by a fake telephone line: call, exchange, copy of a save.
The modem chip is not emulated: its functions ($FD80E) answer "line established", and bytes go from one queue
to the other at 1,200 bit/s. Everything else (menus, packets, checks, resuming) is the original program.
Usage: python3 tests/test_modem.py ROM [image.png]"""
import sys, os, shutil, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
import md; from md import *
R = bytearray(open(sys.argv[1], 'rb').read()); SIZE = 0x2A80
def put(a, h): b = bytes.fromhex(h); R[a:a+len(b)] = b
put(0xFA556, '7e00 4e75'); put(0xFD80E, '4ef9 000fd000'); put(0xFD82E, '4ef9 000fd040'); put(0xFFF0C, '4e75')   # modem present; functions; line status; serial port
put(0xFD000, '0c000001 6718 0c000002 6712 0c000003 670c 4a00 6604 4278ff0e 7000 4e75 31fc4ef9ff06 21fc000fac90ff08 31fc0001ff0e 31fc0001ff14 7000 4e75')
put(0xFD040+0x10, '31fc0001ff18 4e75'); put(0xFD82E, '4ef9 000fd050')
P = os.path.join(md.BUILD, 'modem.bin'); open(P, 'wb').write(R); shutil.copy(os.path.join(md.BUILD, 'md.so'), os.path.join(md.BUILD, 'md2.so'))
W = lambda m, a: m._ram[(a & 0xFFFF) ^ 1] << 8 | m._ram[((a+1) & 0xFFFF) ^ 1]
B = lambda m, a: m._ram[(a & 0xFFFF) ^ 1]
def ww(m, a, v): m.poke(a, v >> 8 & 255, v & 255)
def get(m, q):                                   # queue: size, read (bit 15: empty), write (bit 15: full), bytes
    r = W(m, q+2)
    if r & 0x8000: return None
    v = B(m, q+6+r); n = (r+1) % W(m, q); w = W(m, q+4) & 0x7FFF; ww(m, q+4, w); ww(m, q+2, n | (0x8000 if n == w else 0)); return v
def add(m, q, v):
    w = W(m, q+4)
    if w & 0x8000: return
    m.poke(q+6+w, v); n = (w+1) % W(m, q); r = W(m, q+2) & 0x7FFF; ww(m, q+2, r); ww(m, q+4, n | (0x8000 if n == r else 0))
def sram(m): m.l.retro_get_memory_data.restype = C.c_void_p; return np.frombuffer((C.c_uint8*0x10000).from_address(m.l.retro_get_memory_data(0)), 'u1')
slot = lambda m: bytes(sram(m)[3:3+2*SIZE:2])
a, b = MD(P), MD(P, 'md2.so'); wire = [None]; pics = []
def step(n=1, ka=(), kb=()):
    for _ in range(n):
        a.run(1, *ka); b.run(1, *kb)
        for x, y in ((a, b), (b, a)):
            if B(x, 0xC6BC) & 0x80:
                for _ in range(2):               # 120 bytes per second
                    v = get(x, W(x, 0xC6C6))
                    if v is None: break
                    if wire[0]: v = wire[0](v)
                    if B(y, 0xC6BC) & 0x80: add(y, W(y, 0xC6C2), v)
def tap(ka=(), kb=(), w=30): step(4, ka, kb); step(w)
def pic(): x, y = a.shot(), b.shot(); s = Image.new('RGB', (x.width*2, x.height)); s.paste(x, (0, 0)); s.paste(y, (x.width, 0)); pics.append(s)
# a real save, written by the game ($11AE6) on the first console
a.run(2460); s0 = a.save()
for k, n in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): a.tap(k, 4, n)
match = a.save(); _, _, ram = a.call(0x11AE6, dict(a0=0x200003)); save = sram(a).copy()
def reload(data):                                # does the game accept this save? ($119AA, checksums)
    a.load(match); sram(a)[3:3+2*SIZE:2] = np.frombuffer(data, 'u1'); return a.call(0x119AA, dict(a0=0x200003, a2=0x205483), stops=(0x11AAA,))[0] != 0x11AAA
# both consoles open MODEM; one dials "5" and calls, the other waits for the ring
def boot(m): m.tap('start', 4, 120); [m.tap('down', 4, 25) for _ in range(4)]; m.tap('a', 4, 200)
a.load(s0); boot(a); b.run(2460); boot(b); ready = (a.save(), b.save())
def transfer(cut=None):
    a.load(ready[0]); b.load(ready[1]); sram(a)[:] = save; sram(b)[:] = 255; wire[0] = None
    for k in ('up', 'up', 'c'): tap((k,))
    pic()
    for k in ('down', 'down', 'down', 'c'): tap((k,))
    ww(b, 0xFF10, 1); step(3); ww(b, 0xFF10, 0); step(200); pic()
    tap(('c',), (), 10); tap((), ('down',), 10); tap((), ('c',), 120); pic(); tap(('c',), (), 30); tap((), ('c',), 2); hits = 0
    for i in range(30000):
        step()
        if i == 2000: pic()
        if cut and not hits and i > 30 and W(b, 0xC558) >= cut and W(b, 0xC558) < 20000: wire[0] = lambda v: v ^ 0x55; step(12); wire[0] = None; hits = 1     # twelve frames of noise
        if W(b, 0xC540) & 0x7FFF == 0x20: break
    pic(); return i, slot(b)
good = bytes(save[3:3+2*SIZE:2]); fails = 0; print('starting save read back by the game:', reload(good))
for cut in (None, 200, 800, 1600, 6000):
    n, got = transfer(cut); bad = [i for i in range(SIZE) if got[i] != good[i]]; ok = reload(got)
    print('clean line' if cut is None else 'cut around %d' % cut, ':', '%.0f s,' % (n/59.92), len(bad), 'wrong bytes', (bad[0], bad[-1]) if bad else '', '; accepted by the game:', ok)
    hole = cut is not None and cut < 1024+504; fails += bool(bad) != hole or (bad and not (bad[0] >= 0x400 and bad[-1] < 0x600)) or ok == bool(bad)
    if cut is None and len(sys.argv) > 2:
        s = Image.new('RGB', (640, 224*len(pics))); [s.paste(x, (0, 224*i)) for i, x in enumerate(pics)]; s.save(sys.argv[2])
os.remove(P); print('mismatches:', fails); sys.exit(bool(fails))
