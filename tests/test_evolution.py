"""Money in campaign, evolving (進化) and improving (改良), rewritten then compared with the game.
Usage: python3 tests/test_evolution.py ROM [cases=2000]"""
import sys, os, random, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000; rom = m.rom; rng = random.Random(7); bad = collections.Counter(); seen = collections.Counter()
UNIT, MODEL, GROUP = 0x2B1F2, 0x280EC, 0x2A144
w = lambda b, a: int(b[a]) << 8 | int(b[a+1])
l = lambda b, a: w(b, a) << 16 | w(b, a+2)
pokel = lambda a, v: m.poke(a, *v.to_bytes(4, 'big'))
price = lambda i: w(rom, UNIT+34*i+14)
m.run(2460); m.tap('start', 4, 120)
while m.ram()[0xCD39] != 2: m.run(9, 'down'); m.run(16)
m.tap('a', 6, 420); m.tap('a', 6, 320); m.tap('a', 6, 900); pokel(0xCC10, 0xFFFFC800); m.poke(0xCC17, 0); S = m.save()
def unit(i, n, xp, funds):
    m.poke(0xB000, 20, 20, i >> 8, i & 255, n, 30, 5, 5, 5, 5, 255, 255, 255, 255, xp, 0, 0, 0); pokel(0xCD0C, 0xFFFFB000); pokel(0xCD10, UNIT+34*i); pokel(0xC800, funds)
for _ in range(N):
    i, n, xp, funds = rng.randrange(690), rng.randrange(1, 11), rng.choice((250, 250, 250, 249, 0)), rng.choice((60000, 60000, 500)); t = rom[UNIT+34*i+0x16]
    # evolve: $EF3C, after the base check; four slots per type at $FF9E00
    peers = [j for j in range(690) if rom[UNIT+34*j+0x16] == t and rom[MODEL+12*j+6] == rom[MODEL+12*i+6]]
    row = sorted(rng.sample(peers, min(len(peers), rng.randrange(0, 5))), key=lambda j: rom[MODEL+12*j]); row += [0xFFFF]*(4-len(row))
    m.load(S); unit(i, n, xp, funds); m.poke(0x9E00+8*t, *[b for v in row for b in (v >> 8, v & 255)]); a = m.call(0xEF3C)[1]; aim = rom[MODEL+12*i+1]
    if aim > 127: want = 1, None, None
    elif row[0] == 0xFFFF: want = 2, None, None
    else:
        k = (aim - rom[MODEL+12*row[0]]) & 255; k = 0 if k > 127 else k; to = row[k] if k < 4 else 0xFFFF
        cost = ((price(to) - price(i)//2) & 0xffff)*n if to < 690 else 0
        want = (2 if k > 3 else 3 if xp != 250 else 2 if to == 0xFFFF else 6 if cost > funds else 0), cost, to
    got = a[0] & 255; seen['evolution '+('possible' if not got else 'refused')] += 1
    if got != want[0] or not got and (a[1] & 0xffffffff, a[2] & 0xffff) != want[1:]: bad['evolve'] += 1
    # change: $EFF8; experience drops to zero (改良 restores it afterwards)
    if not got:
        m.load(S); unit(i, n, xp, funds); b = m.call(0xEFF8, dict(d1=want[1], d2=want[2]), stops=(0xF06E,))[2]
        if l(b, 0xC800) != funds-want[1] or w(b, 0xB002) != want[2] or b[0xB00E] or b[0xB005] != rom[UNIT+34*want[2]+12]: bad['change'] += 1
    # improve: list offered, $F09E; status 1 available or 3 discarded
    m.load(S); unit(i, n, xp, funds); st = [rng.randrange(256) for _ in range(192)]; m.poke(0xCA00, *st); b = m.call(0xF09E, stops=(0xF10C,))[2]
    ok = [j for j in (w(rom, GROUP+10*rom[MODEL+12*i+7]+2*k) for k in range(5)) if j < 0x8000 and (st[j >> 2] >> 2*(j & 3)) & 3 in (1, 3)]
    if w(b, 0xD0E0) != len(ok) or [w(b, 0xD0E6+4*k) for k in range(len(ok))] != ok: bad['improve'] += 1
    seen['improvements offered'] += len(ok)
# campaign: the funds from one scenario to the next
kept = set()
for cash in 0, 5000, 60000:
    m.load(S); pokel(0xC800, cash); m.poke(0xCDC3, 0); m.poke(0xCC37, 1); a = m.ram(); b = m.call(0x6488, limit=900)[2]
    k = n = 0
    for c in range(0xA000, 0xB000):
        if a[c] < 128 and rom[0x19B7C+int(a[c])]:
            n += int(a[0xC900+k]) if rom[0x19B7C+int(a[c])] in (0x80, 0xA0) else 0; k += 1
    kept.add(l(b, 0xC800) - n - w(rom, 0x7EF28+112+0x20+6))
print(N, 'cases;', dict(seen), '; mismatches:', dict(bad) or 0, '; money kept when changing scenario:', kept); sys.exit(bool(bad) or kept != {0})
