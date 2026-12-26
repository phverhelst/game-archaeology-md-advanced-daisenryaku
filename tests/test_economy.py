"""Money, weather and models, rewritten then compared with the game.
Usage: python3 tests/test_economy.py ROM [cases=1000]"""
import sys, os, random, collections, ctypes as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 1000; rom = m.rom; rng = random.Random(1991); ram0, call0 = m.ram, m.call
m.ram = lambda: bytes(ram0())
m.call = lambda *a, **k: (lambda r: (r[0], r[1], bytes(r[2])))(call0(*a, **k))
w = lambda b, a: b[a] << 8 | b[a+1]
l = lambda b, a: w(b, a) << 16 | w(b, a+2)
pokew = lambda a, v: m.poke(a, v >> 8 & 255, v & 255)
pokel = lambda a, v: (pokew(a, v >> 16), pokew(a+2, v & 65535))
UNIT, MODEL, ARM = 0x2B1F2, 0x280EC, 0x30D96

def income(ram, side):                                                     # $F6BC: durability of its towns and capitals
    n = k = 0
    for a in range(0xA000, 0xB000):
        if ram[a] >= 0x80 or not rom[0x19B7C+ram[a]]: continue
        n += ram[0xC900+k] if rom[0x19B7C+ram[a]] in (0x80+side, 0xA0+side) else 0; k += 1
    return n
def weather(ram, month):                                                   # $8DA2 to $8F08; month of the new day
    i = ram[0xCC2E]*12 + month-1; rain = rom[0x8F46+i]; t = rom[0x8F0A+i]; d = SEED() % 65536 % 200
    k = 0 if d < t else 1 if d < 2*t else 2 if d < 100+t else 3
    sky = rom[0x8F82 + 4*ram[0xCC1F] + k]; acc = min(12, max(0, ram[0xCC2C] + sky - 1)); g = acc//3
    ground = 0 if not ram[0xCC26] or not g else min(2, g) if rain else min(5, g+2)
    show = 0 if not ram[0xCC26] else sky if rain or sky < 2 else sky+2
    return sky, acc, show, ground
def tomorrow(ram):
    y, mo, d = ram[0xCC14], ram[0xCC15], ram[0xCC16]
    last = [31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][mo-1]
    return (y, mo, d+1) if d < last else (y, mo+1, 1) if mo < 12 else (y+1, 1, 1)
def refuel(ram, u, funds, seed):                                           # $E3C2 with D0 = 3: at its base
    f = UNIT + 0x22*w(ram, u+2); n = ram[u+4] & 15; each = 1 if rom[f+0x19] & 16 else n; full = 1; r = bytearray(ram[u:u+24])
    p = (rom[f+0x13] & 31)*each; fuel = 0
    while r[5] != rom[f+12]:
        if (fuel+p+19)//20 > funds: full = 0; break
        fuel += p; r[5] += 1
    funds -= (fuel+19)//20
    arms = [ARM + 14*w(rom, f+0x1A+2*i) for i in range(4)]
    funds += (sum(r[6+i]*rom[a+8] for i, a in enumerate(arms))*each + 9)//10; r[6:10] = bytes(4); s = 0
    for i, a in enumerate(arms):
        while r[6+i] != rom[a+10+(ram[u+0x10] >> 5 & 3)]:
            r[6+i] += 1; s += rom[a+8]*each
            if (s+9)//10 > funds: r[6+i] -= 1; s -= rom[a+8]*each; full = 0; break
    funds -= (s+9)//10; miss = (rom[f+0x12] & 15) - n; k = rom[f+0x13] >> 5
    if miss and k and not ram[u+4] & 64:
        for _ in range(min(miss, seed % k + 1)):
            if w(rom, f+14) > funds: break
            funds -= w(rom, f+14); n += 1; r[4] |= 64
        r[4] = r[4] & 0xF0 | n
    return bytes(r), funds, full
SEED = lambda: C.c_uint32.in_dll(m.l, 'tr_call_seed').value          # the randomness at the time of the call
state = lambda st, i: st[i >> 2] >> 2*(i & 3) & 3
def mark(st, i, v): st[i >> 2] = st[i >> 2] & ~(3 << 2*(i & 3)) & 255 | v << 2*(i & 3)
def may(ram, side, i):                                                     # nationality and types allowed by the scenario
    e, t = MODEL+12*i, rom[UNIT+0x22*i+0x16]
    return l(rom, 0x99AA+4*rom[e+6]) >> ram[0xC80F+32*side] & 1 and ram[0xCC09+(t >> 3)] >> (t & 7) & 1
def catalogue(ram, st, side):                                              # $989A
    A = [0xFFFF]*256; room = 0xA2F4 + 0x2C*ram[0xC80F+32*side]
    for i in range(690):
        e, t = MODEL+12*i, rom[UNIT+0x22*i+0x16]; rank = rom[e]
        if state(st, i) != 1 or not may(ram, side, i) or rank > 127: continue
        if A[4*t] < 0x8000:
            rank = (rank - rom[MODEL+12*A[4*t]]) & 255
            if rank > 127: continue
        n = rom[room+t]
        if not n: continue
        while rank >= n:
            for j in range(n-1): A[4*t+j] = A[4*t+j+1]
            A[4*t+n-1] = 0xFFFF; rank -= 1
        old = A[4*t+rank]
        if old > 0x7FFF or w(rom, e+4) >= w(rom, MODEL+12*old+4): A[4*t+rank] = i
    return A
def develop(ram, side, seed):                                              # $93FC, computer side without a player of the same nation
    st = bytearray(ram[0xCA00:0xCAC0]); funds = l(ram, 0xC800+32*side); A = [w(ram, 0x9E00+2*i) for i in range(256)]; left = 29 - ram[0xCC16]; room = 0xA2F4 + 0x2C*ram[0xC80F+32*side]; got = []
    for i in range(690):
        e, t = MODEL+12*i, rom[UNIT+0x22*i+0x16]; rank = rom[e]
        if state(st, i) or w(ram, 0xCC14) < w(rom, e+4) or left <= 0 or seed % left or not may(ram, side, i): continue
        old = w(rom, e+8)
        if old < 0x8000 and state(st, old) not in (1, 3): continue
        if rom[e+10] & ram[0xCC08] != rom[e+10]: continue
        slot = None; mode = 3
        if rank < 128:
            if A[4*t] < 0x8000:
                rank = (rank - rom[MODEL+12*A[4*t]]) & 255
                if rank > 127: continue
            n = rom[room+t]
            if not n: continue
            if rank and (rank-1 >= n or A[4*t+rank-1] > 0x7FFF): continue
            if rank >= n: mode = 0x80
            else: slot = 4*t+rank; mode = 0 if A[slot] > 0x7FFF else 3
        else: mark(st, i, 1); A = catalogue(ram, st, side); got.append(i); continue      # outside any lineage: free
        if w(rom, e+2) > funds: mark(st, i, mode & 3); continue
        funds -= w(rom, e+2); got.append(i)
        if mode < 128 and slot is not None and A[slot] < 0x8000: mark(st, A[slot], 3)
        mark(st, i, 1); A = catalogue(ram, st, side)
    return bytes(st), funds, got

m.run(2460); m.tap('start', 4, 120)
while m.ram()[0xCD39] != 2: m.run(9, 'down'); m.run(16)
m.tap('a', 6, 420); m.tap('a', 6, 320); m.tap('a', 6, 900); pokel(0xCC10, 0xFFFFC800); m.poke(0xCC17, 0); S = m.save(); bad = collections.Counter(); done = collections.Counter()
for it in range(N):
    # the next day: 200 cells with a random owner, some of them out of play
    m.load(S); m.poke(0xA000, *[1]*4096)
    for c in rng.sample(range(4096), 200): m.poke(0xA000+c, rng.randrange(16, 58) | (128 if rng.random() < .2 else 0))
    m.poke(0xC900, *[rng.randrange(0, 130) for _ in range(256)]); m.poke(0xCC1F, rng.randrange(4)); m.poke(0xCC2C, rng.randrange(13)); m.poke(0xCC26, rng.random() < .9); m.poke(0xCC2E, rng.randrange(5)); m.poke(0xCC18, 50)
    m.poke(0xCC14, rng.randrange(39, 46), rng.randrange(1, 13), rng.randrange(1, 29)); [pokel(0xC800+32*k, rng.randrange(60000)) for k in range(8)]; pokel(0x20, rng.randrange(1, 1 << 32)); a = m.ram()
    b = m.call(0x8D5E)[2]; seed = bytearray(a); g = bytearray(a); g[0xC900:0xCA00] = bytes(min(100, v+10) if v < 100 else v for v in a[0xC900:0xCA00]); day = tomorrow(a)
    sky, acc, show, ground = weather(a, day[1])
    if tuple(b[0xCC14:0xCC17]) != day: bad['date'] += 1
    if (b[0xCC1F], b[0xCC2C], b[0xCDAA], b[0xCDAB]) != (sky, acc, show, ground): bad['weather'] += 1
    if bytes(b[0xC900:0xCA00]) != bytes(g[0xC900:0xCA00]): bad['repair'] += 1
    if any(l(b, 0xC800+32*k) != l(a, 0xC800+32*k) + income(g, k) for k in range(8)): bad['income'] += 1
    # buying and resupplying a random model
    m.load(S); i = rng.randrange(690); f = UNIT+0x22*i; u = 0xB000; side = 0
    pokel(0xC800, 50000); pokel(0xCD0C, 0xFFFFB000); pokel(0xCD10, f); a = m.ram(); b = m.call(0xFC96, dict(d1=20, d2=20))[2]; n = rom[f+0x12] & 15
    if l(b, 0xC800) != 50000 - n*w(rom, f+14) or b[u+4] != 128 | n or b[u+5] != rom[f+12] or b[u+14] or list(b[u+6:u+10]) != [rom[ARM+14*w(rom, f+0x1A+2*j)+10] for j in range(4)]: bad['purchase'] += 1
    m.load(S); funds = rng.choice((0, 50, 500, 60000)); pokel(0xC800, funds); pokel(0xCD0C, 0xFFFFB000); pokel(0xCD10, f); load = rng.randrange(4)
    m.poke(u, 20, 20, i >> 8, i & 255, (rng.randrange(n)+1 if n else 0) | rng.choice((0, 64)), rng.randrange(rom[f+12]+1), *[rng.randrange(rom[ARM+14*w(rom, f+0x1A+2*j)+10+load]+1) for j in range(4)], 255, 255, 255, 255, 0, 0, load << 5)
    a = m.ram(); end, regs, b = m.call(0xE3C2, dict(d0=3, a0=0), stops=(0xE538,)); q = w(b, 0x20); r, left, full = refuel(a, u, funds, q)
    if bytes(b[u:u+24]) != r or l(b, 0xC800) != left or b[0xCDB8] != full: bad['resupply'] += 1
    # development
    m.load(S); k = 6; m.poke(0xCC17, k); pokel(0xCC10, 0xFFFFC800+32*k); m.poke(0xC80F+32*k, rng.randrange(1, 19)); m.poke(0xCC14, rng.randrange(39, 46), rng.randrange(1, 13), rng.choice((28, 28, 27, 1, 15, 30))); m.poke(0xCC08, rng.choice((0, 255, rom[0x7EF28+112*rng.randrange(44)+0x19]))); pokel(0xC8C0, rng.choice((0, 3000, 60000))); m.poke(0xC809, 0)
    y = w(m.ram(), 0xCC14) - rng.choice((0, 1, 256)); st = bytearray(192)
    for j in range(690):
        if w(rom, MODEL+12*j+4) < y: mark(st, j, 1)
    m.poke(0xCA00, *st); b = m.call(0x989A)[2]; cat = catalogue(b, bytes(b[0xCA00:0xCAC0]), k)
    if any(w(b, 0x9E00+8*t+2*j) != cat[4*t+j] for t in range(44) for j in range(4)): bad['catalogue'] += 1
    m.load(S); m.poke(0x9E00, *b[0x9E00:0xA000]); m.poke(0xC800, *b[0xC800:0xCAC0]); m.poke(0xCC00, *b[0xCC00:0xCC40]); pokel(0x20, rng.randrange(1, 1 << 32)); a = m.ram(); b = m.call(0x93FC)[2]; st, left, got = develop(a, k, SEED() >> 16); done['models developed'] += len(got)
    if bytes(b[0xCA00:0xCAC0]) != st or l(b, 0xC8C0) != left: bad['development'] += 1
print(N, 'cases;', dict(done), '; mismatches:', dict(bad) or 0); sys.exit(bool(bad))
