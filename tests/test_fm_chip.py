"""Replays the same orders in Genesis Plus GX's YM2612 and writes its samples (build/fm.raw), read by tests/test_fm_chip.js.
Usage: python3 tests/test_fm_chip.py (after node tests/test_fm_chip.js ROM write)"""
import ctypes as C, json, os, sys
import numpy as np
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'); l = C.CDLL(os.path.join(B, 'md.so'))
l.YM2612Init(); l.YM2612Config(int(sys.argv[1]) if len(sys.argv) > 1 else 2); out = open(os.path.join(B, 'fm.raw'), 'wb')
for s in json.load(open(os.path.join(B, 'fm.json'))):
    l.YM2612ResetChip(); buf = (C.c_int*(2*s['n']+8))(); t = 0
    for at, p, v in s['log']:
        if at > t: l.YM2612Update(C.byref(buf, 8*t), at-t); t = at
        l.YM2612Write(p, v)
    l.YM2612Update(C.byref(buf, 8*t), s['n']-t); out.write(np.frombuffer(buf, 'i4', 2*s['n']).tobytes())
