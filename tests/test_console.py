"""Prepares and runs tests/test_console.js. Usage: python3 tests/test_console.py ROM"""
import sys, os, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'engine'))
from match import Match
import basic
e = Match(sys.argv[1]); bad = 0
with tempfile.TemporaryDirectory() as d:
    for name, sc, setup in ('small map', 0, basic.lay), ('Poland', 0, None), ('scenario 14', 14, None):
        e.begin(sc, setup); pc = e.run(0x8652, [0x867A]); f = [os.path.join(d, x) for x in 'ab']
        for p in f: open(p, 'wb').write(bytes(e.ram)+b''.join(int(v).to_bytes(4, 'little') for v in e.r[:16])); p == f[0] and e.run(0x867A, [0x8680])
        r = subprocess.run(['node', os.path.join(H, 'test_console.js'), sys.argv[1], *f], capture_output=True, text=True); print(name, ':', r.stdout.strip() or r.stderr[-300:]); bad |= r.returncode
sys.exit(bad)
