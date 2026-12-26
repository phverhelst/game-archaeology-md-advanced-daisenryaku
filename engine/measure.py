"""The computer's character, measured from the outside: games in parallel, each deed recorded, and traits that can be removed from a side.
    python3 engine/measure.py ROM deeds  [games per scenario=3] [days=12]          what it does, over the 43 scenarios -> build/deeds.json
    python3 engine/measure.py ROM traits [games per trait=300] [small|large|islands]   what each trait is worth -> build/traits-MAP.json
One process per core: the engine's memory belongs to each loaded library."""
import sys, os, json, math, time, hashlib, collections, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import translate, basic
from match import Match
# Each trait is C code slipped into the program. It only acts for the flagged sides, one byte per trait in the save memory, which the game does not use here.
GO_OUT = 'pc=rd32(A7);A7+=4;goto dispatch;'
FIX = [('really fears retaliation', 0x1FFF0, 'A6=0x2b1f2u+34*rd16(A0+2);', "retaliation is estimated with the enemy's weapons, not its own"),
            ('capped score', 0x1FEC2, 'if(c)D1=(D1&~255u)|250;', "the score of a target close to its capital no longer wraps back to zero"),
            ('attacks everything', 0x1FF70, 'wr8(0xff086eu,5);', 'the preference table no longer holds it back')]
MAPS = dict(small=(0, basic.lay, (0, 6)), large=(basic.SCENARIO, basic.large, (0, 2)), islands=(basic.SCENARIO, lambda m: basic.large(m, True), (0, 2)))
PASSES = [('garrison', 0x1EC1C), ('withdrawal', 0x1E53E), ('loadout choice', 0x1DE92), ('engineers', 0x1BF56), ('bombing', 0x1C94A), ('suppliers', 0x1C62A), ('artillery', 0x1B5BC), ('freeing towns', 0x1D746), ('capture', 0x1A02E),
          ('resupply', 0x1B898), ('reconnaissance', 0x1D908), ('attack', 0x1ABE6), ('capture by transport', 0x19FC8), ('boarding', 0x1B136), ('pickup', 0x1B3B8), ('merging', 0x1C40E), ('holding the position', 0x1E48C),
          ('invasion', 0x1DA42), ('following the front', 0x1E7E8), ('purchases', 0x207EE), ('transport planes', 0x1CAB6), ('landings', 0x1CE2C), ('trains', 0x1D43A), ('evolutions', 0xEE48), ('automatic refuels', 0x1159C)]
TRAITS = [(n, a, c) for n, a, c, _ in FIX]+[('no '+n, a, GO_OUT) for n, a in PASSES]
# journal: counter at $200000, then 12-byte lines
NOTE = lambda t, a, b: ('{uint32_t q=rd32(0x200000u);if(q<4000){uint32_t w=0x200100u+12*q,ua=%s,ub=%s;wr32(0x200000u,q+1);wr8(w,%d);wr8(w+1,rd8(0xffcc17u));wr8(w+2,rd8(0xffcc18u));wr16(w+3,rd16(ua+2));wr8(w+5,rd8(ua+4)&15);'
                        'wr16(w+6,ub?rd16(ub+2):0);wr8(w+8,ub?rd8(ub+4)&15:0);wr8(w+9,255);wr8(w+10,255);wr32(0x200008u,w);wr32(0x20000cu,ua);wr32(0x200010u,ub);}}') % (a, b, t)
ITSELF, TARGET = 'rd32(0xffcd0cu)', 'rd32(0xffcd42u)'
DEEDS = {0xD688: NOTE(1, ITSELF, TARGET), 0xB3FA: NOTE(2, ITSELF, '0u'), 0xAEB8: NOTE(3, ITSELF, '0u'), 0xFD58: NOTE(4, ITSELF, '0u'), 0xEDD4: NOTE(5, ITSELF, TARGET), 0xBF24: NOTE(6, ITSELF, '0u'),
         0xC6B0: '{uint32_t w=rd32(0x200008u);if(w){uint32_t a=rd32(0x20000cu),b=rd32(0x200010u);wr8(w+9,rd8(a)==255?0:rd8(a+4)&15);wr8(w+10,b?(rd8(b)==255?0:rd8(b+4)&15):0);wr32(0x200008u,0);}}'}
def library(rom):
    hooks = dict(DEEDS)
    for i, (_, a, c) in enumerate(TRAITS): hooks[a] = f'if(sram[{64+i}]>>(rd8(0xffcc17u)&7)&1){{{c}}}'+hooks.get(a, '')
    so = os.path.join(translate.BUILD, 'measure.so'); h = hashlib.sha256(b''.join(open(f, 'rb').read() for f in (rom, *(os.path.join(H, x) for x in ('translate.py', 'core.h', 'run.h'))))+repr(hooks).encode()).hexdigest()
    if not (os.path.exists(so) and os.path.exists(so+'.key') and open(so+'.key').read() == h): translate.main(rom, 'measure', hooks); open(so+'.key', 'w').write(h)
    return so
def open_up(rom, so):
    global E, S; import ctypes as C
    E = Match(rom, so); S = (C.c_uint8*0x10000).from_address(E.l.eng_sram())
def worth(k):
    """What a side's army is worth: the price of each vehicle still there."""
    r = E.ram; n = 0
    for i in range(256):
        a = 0xB000+24*i
        if r[a] < 255 and r[a+15] == k: f = 0x2B1F2+34*(r[a+2] << 8 | r[a+3]); n += (r[a+4] & 15)*(E.rom[f+14] << 8 | E.rom[f+15])
    return n
def towns(k): return sum(E.ram[a] < 128 and E.rom[0x19B7C+E.ram[a]] in (0x80+k, 0x90+k, 0xA0+k, 0xB0+k) for a in range(0xA000, 0xB000))
def game(o):
    """o: scenario or name of a test map, seed, traits {index: mask of sides}, days."""
    sc, seed, traits, days = o; S[:] = bytes(0x10000); pc = E.begin(*(MAPS[sc][:2] if sc in MAPS else (sc, None)), seed); S[:] = bytes(0x10000)
    for i, m in traits.items(): S[64+i] = m
    beginning = E.ram[0xCC18]; sides = [k for k in range(8) if E.ram[0xC809+32*k]]; journal = []; nations = {k: E.ram[0xC80F+32*k] for k in sides}; turns = 0
    while pc != 0xB730 and beginning-E.ram[0xCC18] < days:
        pc = E.step(pc); turns += 1; n = int.from_bytes(bytes(S[0:4]), 'big')
        if sc not in MAPS: b = bytes(S[0x100:0x100+12*n]); journal += [b[12*i:12*i+11] for i in range(n)]
        S[0:4] = [0]*4
    return dict(scenario=sc, sides={k: worth(k) if E.ram[0xC809+32*k] else 0 for k in sides}, towns={k: towns(k) for k in sides}, alive=[k for k in sides if E.ram[0xC809+32*k]], nations=nations, turns=turns, days=beginning-E.ram[0xCC18], journal=[list(x) for x in journal])
def play(rom, works):
    so = library(rom); n = os.cpu_count(); t = time.time()
    with mp.get_context('fork').Pool(n, open_up, (rom, so)) as p: r = p.map(game, works, chunksize=1 if len(works) < 500 else 10)
    print(len(works), 'games,', sum(x['days'] for x in r), 'days, in', round(time.time()-t), 's on', n, 'cores'); return r
def traits(rom, n, gamemap='small'):
    """Symmetrical map: the trait is given to one side, then to the other. Measures: its share of the value of both armies, and of the towns, at the end."""
    A, B = MAPS[gamemap][2]; L = [(gamemap, 1000+g, {}, 999) for g in range(2*n)]+[(gamemap, 1000+g, {i: 1 << k}, 999) for i in range(len(TRAITS)) for k in (A, B) for g in range(n//2)]; R = play(rom, L)
    share = lambda x, k, q='sides': x[q][k]/max(1, sum(x[q].values())); base, bv = ({k: [share(x, k, q) for x in R[:2*n]] for k in (A, B)} for q in ('sides', 'towns')); mean = lambda l: sum(l)/len(l); et = lambda l: math.sqrt(sum((v-mean(l))**2 for v in l)/(len(l)-1)/len(l))
    out = [dict(trait='control', share=mean(base[A]), towns=mean(bv[A]), eliminated=[sum(k not in x['alive'] for x in R[:2*n])/(2*n) for k in (A, B)])]; q = 2*n
    for i, (name, *_ ) in enumerate(TRAITS):
        d, dv, v, vv, lost, gained = [], [], 0, 0, 0, 0
        for k in (A, B):
            l = [share(x, k) for x in R[q:q+n//2]]; c = [share(x, k, 'towns') for x in R[q:q+n//2]]; dv.append(mean(c)-mean(bv[k])); vv += et(c)**2+et(bv[k])**2; lost += sum(k not in x['alive'] for x in R[q:q+n//2]); gained += sum(A+B-k not in x['alive'] for x in R[q:q+n//2]); q += n//2; d.append(mean(l)-mean(base[k])); v += et(l)**2+et(base[k])**2
        out.append(dict(trait=name, effect=mean(d), margin=math.sqrt(v)/2, towns=mean(dv), town_margin=math.sqrt(vv)/2, eliminated=lost/n, eliminates_other=gained/n))
    json.dump(out, open(os.path.join(translate.BUILD, f'traits-{gamemap}.json'), 'w'), ensure_ascii=False, indent=1); print(out[0])
    for x in sorted(out[1:], key=lambda x: x['effect']): print(f"{x['trait']:32}{100*x['effect']:+7.1f} points ± {196*x['margin']:.1f}   towns {100*x['towns']:+6.1f} ± {196*x['town_margin']:.1f}   eliminated {100*x['eliminated']:.0f} %, eliminates {100*x['eliminates_other']:.0f} %")
def deeds(rom, n, days):
    R = play(rom, sorted([(sc, 77+g, {}, days) for sc in range(43) for g in range(n)], key=lambda x: -(x[0] in (36, 18, 17)))); json.dump(R, open(os.path.join(translate.BUILD, 'deeds.json'), 'w')); print(sum(len(x['journal']) for x in R), 'deeds recorded')
if __name__ == '__main__':
    a = sys.argv[3:]; traits(sys.argv[1], int(a[0]) if a else 300, *a[1:]) if sys.argv[2] == 'traits' else deeds(sys.argv[1], int(a[0]) if a else 3, int(a[1]) if len(a) > 1 else 12)
