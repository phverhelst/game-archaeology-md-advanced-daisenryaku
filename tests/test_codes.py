"""Hidden codes ($7D40, table $85BE): all five, played with the pad, and Start held at the end of a game. Usage: python3 tests/test_codes.py ROM"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); r = lambda a: int(m.ram()[a]); ok = []
def row(n):
    for _ in range(20):
        c = r(0xCD39)
        if c == n: return
        m.tap('down' if c < n else 'up', 3, 24)
m.run(2460); m.tap('start', 4, 120); t = m.save()
def standard(code):
    m.load(t)
    for k in code: m.tap(k, 4, 25)
    row(2); m.tap('a', 4, 420); return r(0xCAF6)
ok.append((standard([]), standard(['right', 'left'])) == (0, 1))          # the "editor" line
standard([]); m.tap('a', 4, 320); m.tap('a', 4, 720); t = m.save()          # first scenario loaded
def levels(code):
    m.load(t)
    for k in code: m.tap(k, 4, 25)
    row(4); m.tap('a', 4, 240); v = {r(0xCC27)}
    for _ in range(5): m.tap('a', 4, 60); v.add(r(0xCC27))
    return v
ok.append((levels([]), levels(['right']*3)) == ({0, 1, 2}, {0, 1, 2, 3}))   # fourth spotting level
raw = lambda i: i.tobytes() if hasattr(i, "tobytes") else bytes(i)
def sides(code):
    m.load(t)
    for k in code: m.tap(k, 4, 25)
    a = m.shot(); m.tap('c', 4, 300); b = m.shot(); return sum(x != y for x, y in zip(raw(a), raw(b)))/len(raw(a))
a, b = sides([]), sides(['up']*3); ok.append(b > a + .05)                  # the sides screen opens
m.load(t); row(7); m.tap('a', 4, 900); m.tap('start', 4, 600); m.tap('a', 4, 600); m.tap('b', 4, 120); state = m.save()   # the game starts
def open_up(to): m.trace(1); m.detour(0x5AC6, to); m.run(90); m.trace(0)
def commands(code):                                                       # settings, in campaign: 操作 opens ($12074) or refuses ($126C4)
    m.load(state); m.poke(0xCC38, 0); open_up(0x100CA)
    for k in code: m.tap(k, 4, 25)
    row(2); m.brk(0x12074, 0x126C4); m.l.tr_clear(); m.trace(1); m.tap('a', 4, 120); m.trace(0); return 0x12074 in m.regs()
ok.append((commands([]), commands(['left', 'right', 'left', 'right'])) == (False, True))
def blast(code):                                                           # a B-29 "Enola Gay" (model 265) on an airfield: 武装, first loadout
    m.load(state); q = m.ram(); y, x = int(q[0xC80C]), int(q[0xC80D]); m.poke(0xA000+64*y+x, 18); [m.poke(b, y, x, 265 >> 8, 265 & 255, 3, 200) or m.poke(b+16, 0) for b in (0xB000, 0xD000)]
    m.poke(0xCD0C, 255, 255, 0xB0, 0); m.poke(0xCD10, *(0x2B1F2+34*265).to_bytes(4, 'big')); open_up(0xE110)
    for k in code: m.tap(k, 4, 25)
    m.brk(0xF60C, 0xE23C); m.l.tr_clear(); m.trace(1); m.tap('a', 4, 60); m.trace(0); return 0xE23C in m.regs()
ok.append((blast([]), blast(['left']*3)) == (False, True))
def end(*pressed):                                                          # end of a Standard game: results, or scene if Start is held
    m.load(state); m.poke(0xCC38, 1); m.brk(0x1D3E); m.l.tr_clear(); m.trace(1); m.detour(0x5AC6, 0xB6CA); m.run(90, *pressed); m.run(60); m.trace(0); return len(m.regs()) > 0
ok.append((end(), end('start')) == (False, True))
print('editor, spotting, sides, controls, bomb, Start:', ok); sys.exit(not all(ok))
