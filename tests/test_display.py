"""The combat scenes replayed by the page against those of the emulator, dot by dot.
Usage: python3 tests/test_display.py ROM [number of random scenes]"""
import sys, os, json, random, subprocess, tempfile, zlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
sys.path.insert(0, os.path.join(H, '..', 'engine'))
import ctypes as C
from reference import scenario
T = tempfile.TemporaryDirectory(); R = os.path.join(T.name, 'x.bin'); b = bytearray(open(sys.argv[1], 'rb').read())
b[0x5222:0x5226] = b'\x4e\x71\x4e\x71'; open(R, 'wb').write(b)                # no draw at each frame: randomness no longer depends on loading time
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20; m, S = scenario(R, 0); rom = m.rom; U, W = 0x2B1F2, 0x30D96
w = lambda a: rom[a] << 8 | rom[a+1]; f = lambda i: U+34*i; arm = lambda i, j: W+14*w(f(i)+26+2*j)
rnd = random.Random(5); O = []
fixed = [dict(a=0x128, wa=0, na=10, ea=80, ga=1, t=526, nt=10, et=40, gt=19, wt='auto'), dict(a=0x128, wa=0, na=7, ga=2, t=526, nt=5, gt=6, wt='auto', sky=4, soil=3),
         dict(a=3, wa=0, na=10, ga=1, t=30, nt=10, gt=1, wt='auto'), dict(a=519, wa=0, na=10, ga=1, t=526, nt=10, gt=2, wt='auto', dist=3), dict(a=671, wa=0, na=5, ga=62, t=679, nt=5, gt=62, wt='auto'),
         dict(a=681, wa=0, na=10, ea=200, ga=1, gt=16, bomb=1, dist=4), dict(a=680, wa=0, na=6, ea=200, ga=1, gt=16, bomb=1)]
while len(O) < N:
    a, t, j = rnd.randrange(1, 671), rnd.randrange(1, 671), rnd.randrange(2)
    if arm(a, j) == W or not rom[f(a)+18] & 15 or not rom[f(t)+18] & 15: continue
    r = rom[arm(a, j)+9] >> 4; g = lambda: rnd.choice([1, 2, 3, 4, 5, 6, 8, 16, 19, 20])
    O.append(dict(a=a, wa=j, na=rom[f(a)+18] & 15, ea=rnd.randrange(250), ga=g(), t=t, nt=rom[f(t)+18] & 15, et=rnd.randrange(250), gt=g(), wt='auto', sky=rnd.randrange(5), dist=r if r > 1 else 1, seed=rnd.randrange(1, 1 << 32)))
O = fixed+O; bad = 0
g = lambda n, t=C.c_uint32: t.in_dll(m.l, n); idle = next(a for a in range(0x200, len(rom), 2) if rom[a:a+2] == b'\x60\xfe')
def go(at, to, regs=()):
    rr = g('tr_call_regs', C.c_uint32*15)
    for q, v in enumerate(regs): rr[q] = v
    for n, v in (('tr_nstop', 0), ('tr_stopped', 0), ('tr_call_mask', (1 << len(regs))-1), ('tr_call_to', to), ('tr_call_ret', idle), ('tr_call_at', at)): g(n).value = v
m.load(S); m.trace(1); go(0x5AC6, idle)                                       # the game waits in an empty loop
while g('tr_call_at').value: m.run(1)
m.run(3); S = m.save()
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['node', os.path.join(H, 'test_display.js'), R, json.dumps(O), d], check=True)
    for i, o in enumerate(O):
        rd = lambda x: open('%s/%d.%s' % (d, i, x), 'rb').read(); ram = rd('ram'); reg = json.loads(rd('reg')); im = np.frombuffer(rd('img'), '<u2').reshape(-1, 224, 320); res = json.loads(rd('res'))
        m.load(S); m.trace(1); pc = reg[0]
        # the emulator gets the same memory, then starts from the same instruction
        for a in range(0xFC00): m._ram[a ^ 1] = ram[a]
        go(idle, pc, reg[1:16])
        seen = {}; real = []
        for n in range(len(im)+280):
            m.run(1); p = m.pic.astype(int); real.append(zlib.crc32(((p >> 13 & 7) << 6 | (p >> 8 & 7) << 3 | p >> 2 & 7).astype('<u2').tobytes()))
        have = set(real); ok = sum(zlib.crc32(x.tobytes()) in have for x in im); r = m.ram(); tot = globals().get('tot', 0)+len(im); same = globals().get('same', 0)+ok
        bad += (int(r[0xC900]) != res['hp']) if 'hp' in res else (int(r[0xD066]), int(r[0xD086])) != (res['a'], res['t'])
        if ok < len(im): print(i, 'images', len(im), 'identical', ok, o)
print(len(O), 'scenes, different results:', bad, '; frames', tot, 'identical', same); sys.exit(bad > 0)
