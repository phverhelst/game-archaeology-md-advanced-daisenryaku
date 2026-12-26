"""The real game, in the emulator, with two bytes changed in memory: the frame wait returns at once and the interrupt does nothing.
Randomness no longer depends on time, and the game can be compared cell by cell with the engine."""
import os, sys, tempfile, ctypes as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
def press(m, key):
    v = m.ram()[0xCD39], m.ram()[0xCD3B]
    for _ in range(14):
        m.run(1, key)
        if (m.ram()[0xCD39], m.ram()[0xCD3B]) != v: break
    m.run(16)
def row(m, n):
    for _ in range(80):
        y = int(m.ram()[0xCD39])+int(m.ram()[0xCD3B])
        if y == n: return
        press(m, 'down' if y < n else 'up')
def scenario(rom, sc, setup=None):
    """State of the game just before 開始, every side given to the computer; setup(m) may change the map."""
    m = MD(rom); m.run(2460); m.tap('start', 4, 120); row(m, 2); m.tap('a', 6, 420); m.tap('a', 6, 320); row(m, sc); m.tap('a', 6, 900)
    if setup: setup(m)
    for k in range(8):
        if m.ram()[0xC809+32*k] == 1: m.poke(0xC809+32*k, 2)
    row(m, 7); m.trace(1); (C.c_uint32*4).in_dll(m.l, 'tr_stop')[0] = 0x8652; C.c_uint32.in_dll(m.l, 'tr_nstop').value = 1; C.c_uint32.in_dll(m.l, 'tr_stopped').value = 0
    m.run(4, 'a')
    while not C.c_uint32.in_dll(m.l, 'tr_stopped').value: before = m.save(); m.run(1)
    return m, before
class Game:
    """Follows the modified version from one stop to the next."""
    def __init__(self, rom, before):
        d = bytearray(open(rom, 'rb').read()); d[0x5AC6:0x5AC8] = b'\x4e\x75'; d[0x518C:0x518E] = b'\x4e\x73'
        self.t = tempfile.TemporaryDirectory(); p = os.path.join(self.t.name, 'x.bin'); open(p, 'wb').write(d); self.m = m = MD(p); m.load(before); m.poke(0x120, 0); m.trace(1)
    def until(self, stops, limit=400000):
        m = self.m; g = lambda n: C.c_uint32.in_dll(m.l, n); s = (C.c_uint32*4).in_dll(m.l, 'tr_stop')
        for i, a in enumerate(stops): s[i] = a
        g('tr_nstop').value = len(stops); g('tr_stopped').value = 0
        for _ in range(limit):
            if g('tr_stopped').value: break
            m.run(1)
        return g('tr_stopped').value, m.arr('tr_snap', 0x10000).reshape(-1, 2)[:, ::-1].reshape(-1), list(m.arr('tr_stop_regs', 16, C.c_uint32))
