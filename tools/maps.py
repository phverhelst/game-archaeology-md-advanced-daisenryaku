"""Read, check and search for maps. User guide: docs/maps.md
    python3 tools/maps.py extract ROM 36 [OUTPUT.json]      a map from the cartridge (by default in build/, outside the repository)
    python3 tools/maps.py check ROM MAP.json                what would prevent it from being played
    python3 tools/maps.py search OTHER_ROM                  does this map format exist in another cartridge?"""
import sys, os, json, re
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(H, 'engine'))
from gamemap import *


def save(c, leaving):
    """One map row per file line, so that it can be read and corrected."""
    s = json.dumps({**c, 'cells': 0}, ensure_ascii=False, indent=1); s = re.sub(r'\[[\d\s,]*\]|\{[^{}\[\]]*\}', lambda m: re.sub(r'\s+', ' ', m[0]), s)       # lists of numbers and units on one line
    s = s.replace('"cells": 0', '"cells": [\n\n'+',\n'.join('  '+json.dumps(q) for q in c['cells'])+'\n ]'); open(leaving, 'w', encoding='utf-8').write(s+'\n')
def find(rom, flank=64):
    """Follows every run of at least four plausible addresses, and keeps those that lead to compressed blocks of exactly edge × edge bytes."""
    ok = lambda p: 0x200 <= long(rom, p) < len(rom)-2; seen_list, tables, p = {}, [], 0x200
    while p < len(rom)-16:
        n = 0
        while p+4*n+4 <= len(rom) and ok(p+4*n): n += 1
        if n >= 4:
            good_ones = []
            for i in range(n):
                a = long(rom, p+4*i)
                if a not in seen_list: v = lzss(rom, a, flank*flank) if 32 <= word(rom, a) <= flank*flank else None; seen_list[a] = bool(v) and len(v) == flank*flank and len(set(v)) > 3
                if seen_list[a]: good_ones.append(i)
            if len(good_ones) >= 4: tables.append((p+4*good_ones[0], len(good_ones), good_ones[-1]-good_ones[0]+1))
        p += max(2, 4*n if n >= 4 else 2)
    return tables
if __name__ == '__main__':
    what, rom = sys.argv[1], open(sys.argv[2], 'rb').read()
    if what == 'extract':
        n = int(sys.argv[3]); s = sys.argv[4] if len(sys.argv) > 4 else os.path.join(H, 'build', f'map-{n}.json'); os.makedirs(os.path.dirname(os.path.abspath(s)), exist_ok=True); save(fetch(rom, n), s); print('written:', os.path.relpath(s))
    elif what == 'check': l, scores = check(rom, json.load(open(sys.argv[3], encoding='utf-8'))); print('\n'.join(['FAULT '+x for x in l]+['note  '+x for x in scores]) or 'nothing to report'); sys.exit(bool(l))
    elif what == 'find':
        t = find(rom)
        for a, n, over in t: print(f'table at ${a:06X}: {n} blocks of 4,096 bytes over {over} addresses')
        print('' if t else 'nothing found: another size, another compression, or uncompressed maps')
