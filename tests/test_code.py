"""Compares the JavaScript disassembler with Musashi, and the trace with what the emulator executes. Usage: python3 tests/test_code.py ROM"""
import json, os, random, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
out = os.path.join(H, '..', 'build', 'code.json'); subprocess.run(['node', os.path.join(H, 'test_code.js'), sys.argv[1], out], check=True)
ins = json.load(open(out)); D = Dis(sys.argv[1]); n = lambda t: re.sub(r'\s*;\s*', ';', re.sub(r'\s+', ' ', t)).strip()
diff = [(a, t, D.one(a)) for a, k, t in ins if (k, n(t)) != (D.one(a)[0], n(D.one(a)[1]))]
print('instructions differing from Musashi:', len(diff), 'over', len(ins), diff[:3])
m = MD(sys.argv[1]); m.trace(1); m.run(2500); random.seed(5); s = m.save()
for _ in range(6):
    m.load(s)
    for _ in range(60): m.tap(random.choice(['a', 'a', 'c', 'b', 'up', 'down', 'left', 'right', 'start']), 3, random.choice([8, 20, 60]))
known = {a for a, _, _ in ins}; ran = [int(a) for a in np.flatnonzero(m.arr('tr_exec', len(m.rom)))]; miss = [hex(a) for a in ran if a not in known]
print('addresses executed:', len(ran), '; missing from the trace:', len(miss), miss[:5]); sys.exit(bool(diff or miss))
