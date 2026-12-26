"""Does the translated engine play exactly like the game? Compares the 64 KB of memory and the registers at each turn.
Usage: python3 tests/test_engine.py ROM [days of the Urals=1]"""
import sys, os, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'engine'))
from reference import *
from match import Match
import basic
R = sys.argv[1]; bad = 0; e = Match(R)
def compare(name, sc, setup, turns):
    global bad
    m, before = scenario(R, sc, setup); g = Game(R, before); pc, ram, regs = g.until([0x867A]); e.load(ram, regs); cur, n, wrong, tj, tm = 0x867A, 0, 0, 0, 0
    while n < turns:
        stops = [0xB730, 0x867A if cur == 0x8680 else 0x8680]; t = time.time(); q = e.run(cur, stops); tm += time.time()-t; f = g.m.frame
        pc, ram, regs = g.until(stops); tj += g.m.frame-f; d = np.flatnonzero(np.frombuffer(bytes(e.ram), 'u1') != ram); n += cur == 0x867A
        wrong += int((d < 0xFD00).sum()) + (q != pc) + sum(int(regs[k]) != e.r[k] for k in range(16)); cur = q      # above $FFFD00: the stack
        if q == 0xB730 or wrong: break
    print(f'{name}: {n} side turns{", game over" if q == 0xB730 else ""}; mismatches {wrong}; console {tj/59.92:.0f} s, engine {tm:.2f} s'); bad += wrong
def opening(sc):
    """Is the start prepared by match.py the game's? (except funds and models: a draw on the first morning changes them)"""
    global bad
    m, before = scenario(R, sc); ram = m.arr('tr_snap', 0x10000).reshape(-1, 2)[:, ::-1].reshape(-1); e.begin(sc); x = np.frombuffer(bytes(e.ram), 'u1')
    d = [int(a) for lo, hi in ((0xA000, 0xC800), (0xC804, 0xCA00), (0xCC10, 0xCC40)) for a in np.flatnonzero(x[lo:hi] != ram[lo:hi])+lo]; print('start of scenario', sc, ': mismatches', len(d), [hex(a) for a in d[:8]]); bad += len(d)
for sc in 0, 14, 36: opening(sc)
compare('small map', 0, basic.lay, 999); compare('Poland', 0, None, 999); compare('Urals', 36, None, 5*(int(sys.argv[2]) if len(sys.argv) > 2 else 1)); sys.exit(bool(bad))
