"""Does each fix of rules/bugs.py really change something? Real computer turns are replayed with and without it, one at a time.
Usage: python3 tests/test_bugs.py ROM [turns=60]"""
import sys, os, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', d) for d in ('engine', 'rules')]
from match import Match
from game import *
R = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60; e = Match(R); seen = collections.Counter(); n = 0; more = {c: set() for c in BUGS}
class Witness(Game):
    """Records which fixes are consulted, hence which places of the code the turn goes through."""
    def fixes(s, name): s.read_values.add(name); return False
def turn(ram, corrections):
    p = Game(e.rom, bytearray(ram), corrections); p.play_side(); return bytes(p.m[0x20:0x24]+p.m[0xA000:0xCA00])
crossings = collections.Counter(); sc = 0; statuses = []
while len(statuses) < N:                                                              # turns taken from all over
    pc = e.begin(sc % 43, seed=700+sc)
    for t in range(12):
        if pc == 0xB730: break
        if t in (5, 11) and len(statuses) < N: statuses.append(bytes(e.ram))
        pc = e.step(pc)
    sc += 5 if sc % 5 else 7
for ram in statuses:
    p = Witness(e.rom, bytearray(ram)); p.read_values = set(); p.play_side(); base = bytes(p.m[0x20:0x24]+p.m[0xA000:0xCA00])
    for c in p.read_values: crossings[c] += 1; seen[c] += turn(ram, {c}) != base                 # no point replaying if that place is not crossed
    turn(ram, ALL_FIXES)
print(N, 'turns; for each fix: turns where the rule is consulted, turns whose outcome changes')
for c in BUGS: print(f'  {c:18}{crossings[c]:5}{seen[c]:5}')
