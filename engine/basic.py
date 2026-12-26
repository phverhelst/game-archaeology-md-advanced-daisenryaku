"""Two test maps, put in memory in place of a scenario's.
The small one: 14 cells by 10, two sides, four neutral towns, a river and a bridge. The large one, further down: airfields, ports and sea."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
TEXT = """
. . . . f . . r . . . . . .
. B . . . . . r . . m . . .
. . . . . . . r . . m . . .
. . v . . f . r . . . v . .
. . . . . f . r . . . . . .
. . . . . . . = . . . . . .
. . v . . . . r . f . v . .
. . . m . . . r . f . . . .
. . . m . . . r . . . . R .
. . . . . . . r . . . . . .
""".split()
CHIP = {'.': 1, 'f': 2, 'm': 6, 'r': 7, 'B': 26, 'v': 8}
X0, Y0, W, HH = 20, 20, 14, 10
def lay(m, army=None, seed=0):
    """Two symmetrical armies of `army`: list of model numbers."""
    rom = m.rom; ram = m.ram() if callable(m.ram) else bytes(m.ram); kind = lambda c: rom[0x19B7C+c]
    red = next(k for k in range(1, 8) if ram[0xC809+32*k]); cap = [next(c for c in range(69) if kind(c) == 0xA0+k) for k in (0, red)]
    grid = [0x81]*4096
    for i, t in enumerate(TEXT):
        x, y = X0+i % W, Y0+i // W; grid[64*y+x] = {'R': cap[1], 'B': cap[0], '=': 3}.get(t, CHIP.get(t, 1))
    for i in range(0, 4096, 256): m.poke(0xA000+i, *grid[i:i+256])
    m.poke(0xCC20, X0, Y0, X0+W, Y0+HH); m.poke(0xC900, *[100]*256)
    for i in range(256): m.poke(0xB000+24*i, 255)
    base = [ram[0xC806+32*k] << 8 | ram[0xC807+32*k] for k in (0, red)]; seat = [(X0+1, Y0+1), (X0+12, Y0+8)]
    for s, k in enumerate((0, red)):
        m.poke(0xC80C+32*k, seat[s][1], seat[s][0])
        for n, v in enumerate((army or [0x160, 0x160, 0x128, 526, 526])[:8]):
            f = 0x2B1F2+34*v; dx, dy = ((1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 1), (1, 2), (2, 2))[n]; dx, dy = (dx, dy) if not s else (-dx, -dy)
            ammo = [rom[0x30D96+14*(rom[f+0x1A+2*j] << 8 | rom[f+0x1B+2*j])+10] for j in range(4)]
            m.poke(int(base[s])+24*n, seat[s][1]+dy, seat[s][0]+dx, v >> 8, v & 255, rom[f+0x12] & 15, rom[f+12], *ammo, 255, 255, 255, 255, 0, k, 0, 0)


# --- the large map: 26 cells by 16, rotated half a turn; airfields, ports, sea to the north and south ----------------------------------
# lower case: neutral; upper case: owned by the side. Left half; the right one is the same seen from the other side.
HALVES = """
. . . f . . . . . . s s s
. . m . . . v . . . s s s
. . m f . . . . . f s s s
. . . . A . . . . . s s s
. V . . . . . f . P s s s
. . . . = = = = = = = . .
f . . . = . f . v . = = =
. . . V = C . . . . . m .
. m . . = . . f . . . . .
. . . . = V . . . a . f .
. f . . . . . . . . . . .
. . A . . f . . m . s s s
. . . . . . v . . P s s s
. . f . . . . . . . s s s
. m . . v . f . . . s s s
. . . . . . . . . . s s s
""".split()
LEGEND = {'.': 1, 'f': 2, '=': 3, 'm': 5, 's': 34, 'v': 8, 'a': 17}
OWNED = {'V': 9, 'A': 18, 'C': 26, 'P': 36}
KINDS = (15, 15, 15, 14, 30, 30, 36, 36, 36, 26, 27, 24, 0, 0, 4, 28)
SCENARIO, DAYS, FUNDS = 37, 30, 8000                                             # June 1944: almost every kind is allowed


def large(m, islands=False):
    """Two German sides, same models, same slots. `islands`: the sea separates the two halves."""
    sys.path.insert(0, os.path.join(H, '..', 'rules')); from computer import Buyer, distance; from ruleset import State
    grid = [0x81]*4096; sides, headquarters = (0, 2), {}
    for i, t in enumerate(HALVES):
        x, y = i % 13, i//13
        if islands and x == 12: t = 's'
        for k, X, Y in ((0, X0-10+x, Y0+y), (2, X0+15-x, Y0+15-y)):
            grid[64*Y+X] = OWNED[t]+k if t in OWNED else LEGEND[t]
            if t == 'C': headquarters[k] = X, Y
    m.ram[0xA000:0xB000] = grid; m.poke(0xCC20, X0-10, Y0, X0+16, Y0+16); m.poke(0xC900, *[100]*256); m.poke(0xCC18, DAYS)
    for i in range(256): m.poke(0xB000+24*i, 255)
    for k in range(8):
        c = 0xC800+32*k
        if k not in sides: m.poke(c+9, 0); m.poke(c+12, 255, 255); continue
        m.poke(c, *FUNDS.to_bytes(4, 'big')); m.poke(c+9, 2, m.ram[c+10], 1 << k, headquarters[k][1], headquarters[k][0]); m.poke(c+15, 0)
    m.call(0x982C)                                                                    # the models already out on that date; the game only does this later
    j = State(m.rom, m.ram)
    for k in sides:
        m.poke(0xCC17, k); a = Buyer(j); x, y = headquarters[k]; vacant_ones = sorted((distance(x, y, q & 63, q >> 6), q if k == 0 else -q) for q in range(4096) if grid[q] < 34 and grid[q] not in (5,) and grid[q] != 26+k)
        for u, (g, (_, q)) in enumerate(zip([g for g in KINDS if a.model(g) is not None], vacant_ones)): a.side.funds += 10**6; a.produce(j.army(j.side(k))[u], a.model(g), abs(q)); a.side.funds = FUNDS
        for u in j.army(j.side(k)): u.acted = False
    m.poke(0xCC17, 0)
