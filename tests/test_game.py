"""Whole games played in parallel by the cartridge (engine/) and by the rewritten rules (rules/game.py). All the game memory is compared at the end of each turn.
Usage: python3 tests/test_game.py ROM [small|large|islands|scenario number|all] [games=1] [days=99]"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', d) for d in ('engine', 'rules')]
import basic
from match import Match
from game import *
MAPS = dict(small=(0, basic.lay), large=(basic.SCENARIO, basic.large), islands=(basic.SCENARIO, lambda m: basic.large(m, True)))
ZONES = (('randomness', 0x20, 0x24), ('catalogue', 0x9E00, 0xA000), ('gamemap', 0xA000, 0xB000), ('units', 0xB000, 0xC800), ('sides', 0xC800, 0xC900), ('durability', 0xC900, 0xCA00), ('models', 0xCA00, 0xCAC0), ('day', 0xCC10, 0xCC40), ('weather_now', 0xCDAA, 0xCDAC))
def mismatches(p, r):
    """The differences, except what remains written in a unit that has disappeared."""
    out = []
    for z, a, b in ZONES:
        for i in range(a, b):
            if p[i] != r[i] and not (z == 'units' and p[i-(i-a) % 24] >= 254 and r[i-(i-a) % 24] == p[i-(i-a) % 24]): out.append((z, i))
    return out
def compare(e, gamemap, seed, days=99, verbose=True):
    """Returns (identical turns, mismatches of the first wrong turn)."""
    sc, setter = MAPS.get(gamemap) or (int(gamemap), None); pc = e.begin(sc, setter, seed); n = 0; beginning = e.ram[0xCC18]
    while pc != 0xB730 and beginning-e.ram[0xCC18] < days:
        p = Game(e.rom, bytearray(e.ram)); side = p.active_side; before = bytes(e.ram); follow_up = p.play_side(); pc = e.step(pc); r = bytearray(e.ram); r[0xCC17] = r[0xCC17] if follow_up else p.m[0xCC17]; d = mismatches(p.m, r) if follow_up == (pc != 0xB730) else [('end of game', 0)]
        if d and not (pc == 0xB730 and not follow_up and len(d) == 0):
            if verbose: show(e, p, before, r, d, n, side)
            return n, d
        n += 1
    return n, []
def show(e, p, before, r, d, n, side):
    print(f'first mismatch at turn {n}, side {side}, day {before[0xCC14:0xCC17].hex()}:', len(d), 'bytes,', sorted({z for z, _ in d})); seen_ones = set()
    for z, a in d:
        if z == 'units':
            q = a-(a-0xB000) % 24
            if q in seen_ones: continue
            seen_ones.add(q); u = p.unit((q-0xB000)//24); print('  unit', u.n, 'model', u.model.i, 'kind', u.model.kind, 'before', before[q:q+24].hex(' '), '\n    ours', p.m[q:q+24].hex(' '), '\n    game ', r[q:q+24].hex(' '))
        else: print('  ', z, hex(a), before[a], p.m[a], r[a])
        if len(seen_ones) > 5: break
if __name__ == '__main__':
    R = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else 'small'; N = int(sys.argv[3]) if len(sys.argv) > 3 else 1; J = int(sys.argv[4]) if len(sys.argv) > 4 else 99; e = Match(R); wrong = 0
    for c in range(43) if what == 'all' else [what]:
        for g in range(N):
            t = time.time(); n, d = compare(e, str(c), 500+g, J); wrong += bool(d); print(f'{c}, seed {500+g}: {n} identical turns'+(', then a mismatch' if d else '')+f' ({time.time()-t:.0f} s)', flush=True)
    sys.exit(bool(wrong))
