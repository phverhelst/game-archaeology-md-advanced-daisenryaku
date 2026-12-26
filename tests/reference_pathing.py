"""Asks the game where randomly drawn units can go ($193E2), then the route and the arrival ($AB34), on the real maps.
Writes build/pathing.json, read by tests/test_pathing.js. Usage: python3 tests/reference_pathing.py ROM [number]"""
import sys, os, json, random, base64
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); rom = m.rom; random.seed(11); be = lambda b: int.from_bytes(b, 'big'); N = int(sys.argv[2]) if len(sys.argv) > 2 else 600
U = [rom[0x2B1F2+34*i:0x2B1F2+34*i+34] for i in range(690)]; W = lambda w: rom[0x30D96+14*w:0x30D96+14*w+14]
def lzss(a):
    n = be(rom[a:a+2]); a += 2; f = k = 0; p = 0xFEE; win = bytearray(4096); out = bytearray()
    while n >= 0:
        if not k: f = rom[a]; a += 1; k = 8; n -= 1
        k -= 1; reads = f & 128; f = f << 1 & 255
        if reads: x = [rom[a]]; a += 1; out += bytes(x); win[p] = x[0]; p = p+1 & 4095
        else:
            c = be(rom[a:a+2]); a += 2; n -= 1; q = c >> 4
            for _ in range((c & 15)+3): v = win[q]; q = q+1 & 4095; out.append(v); win[p] = v; p = p+1 & 4095
        n -= 1
    return bytes(out[:4096])
NMAPS = 1 + max(rom[0x7EF28+112*i+8] for i in range(44)); MAPS = [lzss(be(rom[0x6F9D0+4*i:0x6F9D4+4*i])) for i in range(NMAPS)]
m.run(2460)
for k, w in (('start', 120), ('down', 120), ('down', 120), ('a', 420), ('a', 220), ('a', 320), ('up', 120), ('a', 720), ('a', 420)): m.tap(k, 4, w)
s = m.save(); out = []
SOIL = lambda c, g: rom[0x2AB3A+12*c+2*g]
while len(out) < N:
    mp = random.randrange(NMAPS); M = MAPS[mp]; ground = random.choice((0, 0, 0, 1, 2, 3, 4, 5)); sky = random.choice((0, 0, 0, 1, 2, 3, 4, 5)); side = random.randrange(8); mask = 1 << side | random.choice((0, 1 << random.randrange(8)))
    t = random.randrange(690); free = [i for i in range(4096) if M[i] < 0x80 and rom[0x238FA+60*U[t][13]+SOIL(M[i], ground)] != 255]
    if len(free) < 30: continue
    at = random.choice(free); y0, x0 = at >> 6, at & 63; near = [i for i in range(4096) if M[i] < 0x80 and i != at and abs((i >> 6)-y0) < 7 and abs((i & 63)-x0) < 7]; spots = [at] + random.sample(near, min(len(near), random.randrange(2, 26)))
    L = []
    for k, i in enumerate(spots):
        q = t if not k else random.randrange(690); c = side if not k or random.random() < .3 else random.randrange(8)
        L.append(dict(y=i >> 6, x=i & 63, t=q, n=random.randrange(1, 11), ammo=[random.choice((0, 3, 3)) for _ in range(4)], side=c, hidden=int(c != side and random.random() < .25), aboard=0, cargo=[]))
    for e in list(L):                                   # a few passengers aboard units of the same side
        if e['side'] == side and e is not L[0] and random.random() < .4:
            for _ in range(random.randrange(1, 4)): e['cargo'].append(len(L)); L.append(dict(y=e['y'], x=e['x'], t=random.randrange(690), n=1, ammo=[0]*4, side=side, hidden=0, aboard=1, cargo=[]))
    if len(L) > 200: continue
    fuel = random.randrange(0, 100); speed = U[t][8]; m.load(s); m.poke(0xA000, *M); buf = [255, 0]*(12*256)
    for k, e in enumerate(L): buf[24*k:24*k+24] = [e['y'], e['x'], e['t'] >> 8, e['t'] & 255, e['n'] | 16*e['aboard'], fuel if not k else 50] + e['ammo'] + (e['cargo']+[255]*4)[:4] + [9, e['side'], 128*e['hidden']] + [0]*7
    m.poke(0xB000, *buf); C0 = 0xC800+32*side
    for q, v in ((0xCD0C, 0xFFFFB000), (0xCD10, 0x2B1F2+34*t), (0xCC10, 0xFFFF0000+C0), (C0+4, 0xFFFFB000)): m.poke(q, *v.to_bytes(4, 'big'))
    m.poke(C0+11, mask); m.poke(0xCC17, side); m.poke(0xCDAA, sky, ground); b = min(speed, fuel); m.poke(0xCD4A, U[t][13]); m.poke(0xCD4C, 0, b, y0, x0); m.poke(0xCD52, side); m.poke(0xCDD2, 1)
    st = m.save(); pc, r, ram = m.call(0x193E2, limit=200)
    dist, flag = bytes(ram[0x5000:0x6000]), bytes(ram[0x7000:0x8000]); goals = [i for i in range(4096) if flag[i] & 3 and i != at]; trips = []
    for g in random.sample(goals, min(2, len(goals))):
        m.load(st); m.poke(0x5000, *ram[0x5000:0x8000])
        pc, r, z = m.call(0xAB34, dict(d1=g & 63, d2=g >> 6), stops=(0xDA28, 0xD176), limit=300)
        if pc == 0xD176: trips.append([g, -1]); continue
        trips.append([g, int(z[0xB000])*64+int(z[0xB001]), int(z[0xB005]), int(pc == 0xDA28)])
    out.append(dict(map=base64.b64encode(M).decode(), ground=ground, sky=sky, mask=mask, units=L, budget=b, fuel=fuel, dist=base64.b64encode(dist).decode(), flag=base64.b64encode(flag).decode(), trips=trips))
json.dump(out, open(os.path.join(BUILD, 'pathing.json'), 'w')); print(len(out), 'computations recorded')
