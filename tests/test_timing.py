"""Where does the time go? Makes the computer play every side and counts the 68000 cycles per routine.
Then replaces two loops with faster versions, checks that they give the same grids, and times again.
Usage: python3 tests/test_timing.py ROM [scenario=36]      (the modified ROM only exists in a temporary file)"""
import sys, os, re, bisect, random, hashlib, subprocess, tempfile, ctypes as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *

def asm(text):
    """Hexadecimal words; 'x:' label; '@x' 16-bit displacement; '66@x' short branch."""
    out, lab, b = [], {}, bytearray()
    for p in text.split():
        if p.endswith(':'): lab[p[:-1]] = len(out)*2
        else: out.append(p)
    for i, p in enumerate(out):
        if p[0] == '@': b += ((lab[p[1:]] - i*2) & 0xffff).to_bytes(2, 'big')
        elif '@' in p: h, l = p.split('@'); b += bytes([int(h, 16), (lab[l] - i*2 - 2) & 0xff])
        else: b += bytes.fromhex(p)
    return bytes(b)
# InitReach ($198E4): the cost depends on the type of cell alone, hence a 256-byte table on the stack, then a plain translation
INIT = asm('4DF9 00FF 5000 43F9 00FF 7000 70FF 7A00 3E3C 007F a: ' + '2CC0 '*8 + '22C5 '*8 + '51CF @a 4FEF FF00 7C00 1C38 CD4A CCFC 003C 4BF9 0002 38FA DAC6 4DF9 0002 AB3A '
           '7A00 1A38 CDAB DA45 DCC5 244F 7E7F 7A00 b: 1A16 14F5 5000 4DEE 000C 51CF @b 70FF 7E1F c: 24C0 51CF @c 43F8 A000 45F9 00FF 6000 7C00 3E3C 03FF d: ' + '1C19 14F7 6000 '*4 + '51CF @d 4FEF 0100 4E75')
# start of SortCells ($19420): four cells out of reach are handled at once
SORTING = asm('4DF9 00FF 5000 4BF9 00FF 7000 3E3C 03FF a: 2C1E 5286 66@b 429D 51CF @a 60@z b: 598E 7A03 c: 1C1E 0C06 00FF 66@d 421D 60@e d: 001D 0041 e: 51CD @c 51CF @a z: 4EF9 0001 9444')
def faster(rom):
    r = bytearray(rom); at = 0xFC800; assert len(set(r[at:at+0x200])) == 1
    r[at:at+len(INIT)] = INIT; r[at+0x100:at+0x100+len(SORTING)] = SORTING
    for a, t in (0x198E4, at), (0x19420, at+0x100): r[a:a+6] = b'\x4e\xf9' + t.to_bytes(4, 'big')
    return bytes(r)

def work(path, sc):
    m = MD(path); r = lambda a: int(m.ram()[a]); cnt = lambda a: int((C.c_uint32*0x80000).in_dll(m.l, 'pf_cnt')[a >> 1])
    m.l.pf_cnt; g64 = lambda n: C.c_uint64.in_dll(m.l, n).value
    def start(lo=0, hi=0): C.c_uint32.in_dll(m.l, 'pf_lo').value = lo; C.c_uint32.in_dll(m.l, 'pf_hi').value = hi; m.l.pf_on(1)
    def push(key):
        v = r(0xCD39), r(0xCD3B)
        for _ in range(14):
            m.run(1, key)
            if (r(0xCD39), r(0xCD3B)) != v: break
        m.run(16)
    def goto(n):
        for _ in range(80):
            y = r(0xCD39)+r(0xCD3B)
            if y == n: return
            push('down' if y < n else 'up')
    m.run(2460); m.tap('start', 4, 120); goto(2); m.tap('a', 6, 420); m.tap('a', 6, 320); goto(sc); m.tap('a', 6, 900)
    S = m.save(); rng = random.Random(5); h = hashlib.sha256()
    for it in range(400):                                                   # both routines, out of context, on random grids
        m.load(S); m.poke(0xCD4A, it % 23); m.poke(0xCDAB, rng.randrange(6))
        m.poke(0xA000, *[rng.randrange(69) | (128 if rng.random() < .2 else 0) for _ in range(4096)]); m.poke(0x5000, *[rng.randrange(256) for _ in range(4096)])
        h.update(bytes(m.call(0x198E4)[2][0x5000:0x8000]))
        m.load(S); m.poke(0x5000, *[255 if rng.random() < .7 else rng.randrange(60) for _ in range(4096)]); m.poke(0x7000, *[rng.choice((0, 4, 8)) for _ in range(4096)]); m.poke(0xCD52, 16)
        h.update(bytes(m.call(0x19420)[2][0x5000:0x8000]))
    m.load(S)
    for k in range(8):
        if r(0xC809+32*k) == 1: m.poke(0xC809+32*k, 2)
    goto(7); start(); m.tap('a', 6, 60)
    names = {}
    for l in open(os.path.join(H, '..', 'explorer', 'code.js'), encoding='utf8'):
        g = re.match(r'([0-9a-f]+)\|[VL?]\|([^|]+)\|', l)
        if g: names[int(g[1], 16)] = g[2]
    names[0xFC800] = '(loops rewritten)'; K = sorted(names); hi = K[bisect.bisect(K, 0x19E7A)]; first = None; tot = {}; frames = wait = irq = allc = 0
    while True:
        while not cnt(0x867A): m.run(5)
        k = r(0xCC17)
        if first is None: first = k
        elif k == first: break
        start(0x19E7A, hi); f = m.frame
        while not cnt(0x8680): m.run(5)
        cyc = m.arr('pf_cyc', 0x80000, C.c_uint64); i = g64('pf_irq'); frames += m.frame-f; irq += i; allc += int(cyc.sum())+i
        for a in np.nonzero(cyc)[0]: n = names[K[max(0, bisect.bisect(K, int(a)*2)-1)]]; tot[n] = tot.get(n, 0)+int(cyc[a])
        print('  side %d: %.0f s' % (k, (m.frame-f)/59.92)); start()
    print('  day 1, every side: %.0f s; interrupt %.1f%%' % (frames/59.92, 100*irq/allc))
    for n, v in sorted(tot.items(), key=lambda x: -x[1])[:10]: print('    %-22s %4.1f %%' % (n, 100*v/allc))
    print('grids', h.hexdigest()[:16])

if len(sys.argv) > 3: work(sys.argv[1], int(sys.argv[2])); sys.exit()
rom, sc = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '36'; sums = []
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, 'x.bin'); open(p, 'wb').write(faster(open(rom, 'rb').read()))
    for t, f in ("original game", rom), ('two loops rewritten', p):
        o = subprocess.run([sys.executable, __file__, f, sc, 'x'], capture_output=True, text=True); print(t); print(o.stdout, o.stderr[-500:]); sums.append(o.stdout.split()[-1])
print('same grids:', sums[0] == sums[1]); sys.exit(sums[0] != sums[1])
