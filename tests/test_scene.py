"""Combat shown or not: same result? And is the order of fire really that of initiative?
Usage: python3 tests/test_scene.py ROM [cases=3000]"""
import sys, os, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000; rng = random.Random(9); A, B = 0xB000, 0xB018
m.run(2460); m.tap('start', 4, 120)
while m.ram()[0xCD39] != 2: m.run(9, 'down'); m.run(16)
m.tap('a', 6, 420); m.tap('a', 6, 320); m.tap('a', 6, 900); S = m.save()
def rand(s):                                                               # $5AF4
    x = s*41 & 0xffffffff; lo, hi = x & 0xffff, x >> 16; return ((lo+hi) & 0xffff) << 16 | lo
def fire(s, n, shots, p, target):
    for _ in range(n*shots):
        s = rand(s)
        if (s & 0xffff) % 100 < p and target: target -= 1
    return s, target
def model(s, a, b):                                                        # (vehicles, rounds, chance, initiative)
    na, nb = a[0], b[0]
    if a[3] > b[3]: s, nb = fire(s, na, a[1], a[2], nb); s, na = fire(s, nb, b[1], b[2], na)
    elif a[3] < b[3]: s, na = fire(s, nb, b[1], b[2], na); s, nb = fire(s, na, a[1], a[2], nb)
    else: s, nb2 = fire(s, na, a[1], a[2], nb); s, na = fire(s, nb, b[1], b[2], na); nb = nb2
    return na, nb, s
two = bad = 0
for it in range(N):
    a, b = [(rng.randrange(1, 11), rng.randrange(k, 3), rng.randrange(101), rng.randrange(8)) for k in (1, 0)]; seed = rng.randrange(1, 1 << 32).to_bytes(4, 'big'); got = []
    for hidden in 0, 1:                                                    # 0: sets up the scene; 1: computation only
        m.load(S); m.poke(A+4, a[0]); m.poke(B+4, b[0]); m.poke(0xCDDB, hidden); m.poke(0x20, *seed)
        for at, x, u, own, foe, shells in (0xD060, a, A, 0xD100, 0xD380, 0xD600), (0xD080, b, B, 0xD380, 0xD100, 0xDB00):
            m.poke(at, 0, 0, 0, x[2], x[1], x[0], x[0], x[3], *[255, 255, u >> 8, u & 255], 0, 0, 0, 0, *[v for q in (own, shells, foe) for v in (255, 255, q >> 8, q & 255)], x[0])
        r = m.call(0xD8D4, stops=(0xD966,))[2]; got.append((int(r[0xD066]), int(r[0xD086]), int.from_bytes(bytes(int(v) for v in r[0x20:0x24]), 'big')))
    two += got[0] != got[1]; bad += got[0] != model(m.seed, a, b)
print(N, 'fights; mismatches between the two computations:', two, '; with the model:', bad); sys.exit(bool(two or bad))
