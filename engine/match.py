"""Makes the computer play against itself, without console or emulator.
Usage: python3 engine/match.py ROM [--scenario 36 | --basic] [--games 20] [--days 200] [--show]"""
import argparse, collections, os, random, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from engine import Engine
import basic
A7 = 0xFFFFFF00
class Match(Engine):
    def poke(self, a, *v):
        for i, x in enumerate(v): self.ram[(a+i) & 0xffff] = int(x) & 255
    def begin(self, sc, setup=None, seed=1, human=False):
        """What STANDARD, ロード and 開始 do, through the game's own routines. `human`: leaves the first side to the player."""
        self.ram[:] = bytes(0x10000); self.r[:16] = [0]*15+[A7]; call = self.call
        self.poke(0x20, *seed.to_bytes(4, 'big')); self.poke(0xCDC3, 1); self.poke(0xCC38, 1); call(0x60C0); self.poke(0xCC37, sc)
        call(0x68E0, dict(a6=0xFFFFB000, d7=255)); self.r[15] = A7; call(0x6488); self.poke(0xCDB9, 1)
        if setup: setup(self)
        for k in range(8):
            if self.ram[0xC809+32*k] == 1 and not human: self.ram[0xC809+32*k] = 2
        self.r[15] = A7; self.poke(0xCDA6, *A7.to_bytes(4, 'big')); return self.run(0x632E, [0x8652])
    def army(self): return {k: sum((self.ram[0xB004+24*i] & 15) for i in range(256) if self.ram[0xB000+24*i] < 0xFE and self.ram[0xB00F+24*i] == k) for k in range(8) if self.ram[0xC809+32*k]}
    def text(self):
        r = self.ram; at = {(r[0xB000+24*i], r[0xB001+24*i]): 'b' if r[0xB00F+24*i] < 2 else 'r' for i in range(256) if r[0xB000+24*i] < 0xFE}; x0, y0, x1, y1 = r[0xCC20:0xCC24]; out = []
        for y in range(y0, y1):
            s = ''
            for x in range(x0, x1):
                c = r[0xA000+64*y+x]; k = self.rom[0x19B7C+(c & 127)]; s += ' ' if c > 127 else at.get((y, x)) or ('BRGY'[(k & 7) >> 1] if k & 0x78 == 0x20 else {0: 'o', 1: 'B', 2: 'B', 3: 'R', 4: 'R'}.get(0 if k & 8 else (k & 7)//2+1, 'V') if k else {6: '^', 7: '~', 2: '%', 3: '='}.get(c, '.')); s += ' '
            out.append((' ' if y & 1 else '')+s)
        return '\n'.join(out)
    def step(self, pc):
        """Plays one side; returns the stop address: 0x8652 (next side) or 0xB730 (over)."""
        return self.run(pc, [0x8652, 0xB730])
SIDE = ['blue 1', 'blue 2', 'red 1', 'red 2', 'green 1', 'green 2', 'yellow 1', 'yellow 2']
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('rom'); p.add_argument('--scenario', type=int, default=0); p.add_argument('--basic', action='store_true'); p.add_argument('--games', type=int, default=1); p.add_argument('--days', type=int, default=999); p.add_argument('--show', action='store_true'); o = p.parse_args()
    m = Match(o.rom); score = collections.Counter(); t = time.time(); days = 0
    for g in range(o.games):
        pc = m.begin(0 if o.basic else o.scenario, basic.lay if o.basic else None, 0x2A6D365A+g*7919); left = m.ram[0xCC18]; first = {k for k in range(8) if m.ram[0xC809+32*k]}
        while pc != 0xB730 and left-m.ram[0xCC18] < o.days:
            if o.show and m.ram[0xCC17] == 0 and (left-m.ram[0xCC18]) % 5 == 0: print(f'--- day {left-m.ram[0xCC18]+1}, vehicles {m.army()}\n{m.text()}')
            pc = m.step(pc)
        n = left-m.ram[0xCC18]; days += n; out = [SIDE[k] for k in sorted(first) if not m.ram[0xC809+32*k]]; end = 'eliminated: '+', '.join(out) if out else 'time over' if pc == 0xB730 else 'stopped'; score[end] += 1
        if o.games <= 20: print(f'game {g+1}: {end} after {n} days, vehicles {m.army()}')
    t = time.time()-t; print(dict(score), f'; {days} days in {t:.1f} s, or {1000*t/max(1, days):.0f} ms per day')
