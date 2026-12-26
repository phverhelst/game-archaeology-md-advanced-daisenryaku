"""The game's maps, both ways: read those of the cartridge, put your own in their place. Format explained in docs/maps.md.

    c = fetch(rom, 36)                a map from the cartridge, as a dictionary (JSON-ready)
    e.begin(c['base'], lambda m: put(m, c), seed)          e: a Match from match.py"""
MAPS, UNITS, SHEETS = 0x6F9D0, 0x8026C, 0x7EF28                      # addresses of the maps and of the unit lists; 112-byte records
OUTSIDE = 0x81                                                             # out-of-play plain
word = lambda b, a: b[a] << 8 | b[a+1]
long = lambda b, a: word(b, a) << 16 | word(b, a+2)
TEAMS = {0: 'absent', 1: 'player', 2: 'computer'}


def lzss(b, a, bound=None):
    """Decompresses from a ($7B98); returns None if that exceeds the bound or the end. The first word counts the compressed bytes, minus one."""
    n = word(b, a); a += 2; f = k = 0; p = 0xFEE; window = bytearray(4096); out = bytearray()
    while n >= 0:
        if a+2 > len(b) or bound and len(out) > bound: return None
        if not k: f = b[a]; a += 1; n -= 1; k = 8
        k -= 1; alone = f & 0x80; f = f << 1 & 255
        if alone: out.append(b[a]); window[p] = b[a]; a += 1; p = p+1 & 4095
        else:
            c = word(b, a); a += 2; n -= 1; q = c >> 4
            for _ in range((c & 15)+3): v = window[q]; out.append(v); window[p] = v; p = p+1 & 4095; q = q+1 & 4095
        n -= 1
    return bytes(out)


def fetch(rom, n):
    """The map, the sides and the starting units of scenario n."""
    f = SHEETS+112*n; gamemap = rom[f+8]; g = lzss(rom, long(rom, MAPS+4*gamemap)); u = long(rom, UNITS+4*gamemap); sides = []
    for k in range(8):
        c = f+0x20+10*k
        if not rom[c+3]: continue
        l = []
        while rom[u] < 128: l.append(dict(model=(rom[u+1] & 3) << 8 | rom[u+2], x=rom[u+1] >> 2, y=rom[u])); u += 3
        u += 1; sides.append(dict(side=k, team=TEAMS[rom[c+3]], nation=rom[c+1], slots=rom[c+2], capital=[rom[c+4], rom[c+5]], funds=word(rom, c+6), allies=[i for i in range(8) if rom[c+8] >> i & 1], units=l))
    x0, x1, y0, y1 = rom[f+15:f+19]
    return dict(base=n, bounds=[x0, y0, x1, y1], date=[rom[f+9], rom[f+10], rom[f+11]], days=rom[f+12], decisive_limit=rom[f+13], climate=rom[f+14], allowed_kinds=list(rom[f+0x1A:f+0x20]), sides=sides, cells=[list(g[64*y:64*y+64]) for y in range(64)])


def check(rom, c):
    """(faults, notes): what would make the game fail, and what the game accepts but may surprise."""
    x0, y0, x1, y1 = c['bounds']; out, notes = [], []; h, l = len(c['cells']), {len(q) for q in c['cells']}; inside = lambda x, y: x0 <= x < x1 and y0 <= y < y1; kind = lambda v: rom[0x19B7C+(v & 127)]
    if not (0 <= x0 < x1 <= 64 and 0 <= y0 < y1 <= 64): return ['bounds: x0 < x1 and y0 < y1, between 0 and 64'], []
    if (h, l) != (64, {64}) and (h, l) != (y1-y0, {x1-x0}): return [f'cells: {h} rows of {sorted(l)}; it takes 64 × 64, or exactly the size of the bounds'], []
    if x1-x0 < 12 or y1-y0 < 10: notes.append('the game window shows 12 × 10 cells: a smaller map does not display well on the console')
    if any(not 0 <= v < 256 or (v & 127) > 68 for q in c['cells'] for v in q): out.append('a cell type is outside 0 to 68')
    if sum(q['slots'] for q in c['sides']) > 256: out.append('more than 256 unit slots in total')
    if sum(bool(kind(v)) for q in c['cells'] for v in q if v < 128) > 256: out.append('more than 256 structures: the durability table overflows')
    g = grid(c); taken_ones = set()
    for q in c['sides']:
        n = f"side {q['side']}: "; x, y = q['capital']
        if not inside(x, y): out.append(n+'the headquarters is off the map')
        elif kind(g[64*y+x]) != 0xA0+q['side']: notes.append(n+'the headquarters is not on one of its capitals (true of eight sides in the game)')
        if len(q['units']) > q['slots']: out.append(n+'more units than slots')
        for u in q['units']:
            if not inside(u['x'], u['y']) or not 0 <= u['model'] < 690: out.append(n+f'unit off the map or unknown model: {u}')
            if (u['x'], u['y']) in taken_ones: out.append(n+f"two units at {u['x']}, {u['y']}")
            taken_ones.add((u['x'], u['y']))
    if len(c['sides']) < 2: out.append('at least two sides are needed')
    return out, notes


def grid(c):
    """The 4,096 bytes, cells outside the bounds marked the way the game does ($6672)."""
    x0, y0, x1, y1 = c['bounds']; g = bytearray([OUTSIDE])*4096; full = len(c['cells']) == 64 and len(c['cells'][0]) == 64
    for j, q in enumerate(c['cells']):
        for i, v in enumerate(q): g[64*(j if full else y0+j)+(i if full else x0+i)] = v
    for y in range(64):
        for x in range(64):
            if not x0 <= x < x1: g[64*y+x] |= 128
            if not y0 <= y < y1: g[64*y+x] = 0xA2                       # whole rows of out-of-play sea
    return bytes(g)


def put(m, c):
    """To pass to Match.begin: replaces in memory what the host scenario (`base`) has just loaded."""
    r, a = m.rom, m.poke; x0, y0, x1, y1 = c['bounds']; m.ram[0xA000:0xB000] = grid(c); a(0xCC20, x0, y0, x1, y1); a(0xCC18, c['days']); a(0xCC14, *c['date']); a(0xCC2E, c.get('climate', 0)); a(0xCC2F, c.get('decisive_limit', 0)); a(0xCC09, *c.get('allowed_kinds', [255]*6))
    for i in range(256): a(0xB000+24*i, *[255]+[0]*23)
    sides = {q['side']: q for q in c['sides']}; first_slot = 0
    for k in range(8):
        f = 0xC800+32*k; q = sides.get(k); slots = q['slots'] if q else m.ram[f+8] if k not in sides and c.get('keep_slots') else 0
        a(f+4, *(0xFFFFB000+24*first_slot).to_bytes(4, 'big')); a(f+8, slots)
        if not q: a(f+9, 0); first_slot += slots; continue
        a(f, *q['funds'].to_bytes(4, 'big')); a(f+9, {'absent': 0, 'player': 1, 'computer': 2}[q['team']], min(q['nation'], 6), sum(1 << i for i in q['allies']) | 1 << k, q['capital'][1], q['capital'][0]); a(f+15, q['nation'])
        for i, u in enumerate(q['units']):
            v = u['model']; t = 0x2B1F2+34*v; charge = [r[0x30D96+14*word(r, t+0x1A+2*j)+10] for j in range(4)]
            a(0xB000+24*(first_slot+i), u['y'], u['x'], v >> 8, v & 255, r[t+18] & 15, r[t+12], *charge, 255, 255, 255, 255, 0, k)
        first_slot += slots
