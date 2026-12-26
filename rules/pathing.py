"""Where a unit can go this turn ($193E2), rewritten to be read and reused. Same model as `reach` in explorer/rom.js."""
from ruleset import *

STOP, BOARDED, ATTACK, ZONE, IN_REACH, TRAP = 1, 2, 4, 8, 64, 128


def around(y, x):
    """The cell then its six neighbours, in the order of $1999C; None off the board."""
    o = y & 1; return [(b*64+a if 0 <= a < 64 and 0 <= b < 64 else None) for b, a in ((y, x), (y+1, x-1+o), (y, x-1), (y-1, x-1+o), (y+1, x+o), (y, x+1), (y-1, x+o))]
def stride(k): return (k+65, k-63, k-1, k-64, k+64, k+1) if k & 64 else (k-65, k+63, k+1, k+64, k-1, k-64)


def costs(j, movement):
    """Cost of entering each cell for this movement mode, given the state of the ground; 255: impassable."""
    if j.__dict__.get('_ground') != j.ground: j._ground, j._costs = j.ground, {}
    t = j._costs.get(movement)
    if t is None: t = j._costs[movement] = [255 if c > 127 else j.rom[0x238FA+60*movement+j.rom[0x2AB3A+12*c+2*j.ground]] for c in range(256)]
    return [t[c] for c in j.m[MAP:MAP+4096]]


def reach(j, y, x, movement, budget, u=None, side=None):
    """Returns (cost, flagmap), two bytes per cell. With `u`, visible enemies that can hurt it stop it on contact,
    and occupied cells are sorted; without it, this is the plain marching distance."""
    cost, flagmap, entry = bytearray(b'\xff'*4096), bytearray(4096), costs(j, movement); allies = j.active.allies; de = y*64+x
    if u:
        from computer import contact_threat
        for v in j.units():
            if v.in_play and not allies >> (v.side & 7) & 1 and not v.aboard and contact_threat(j, v, u):
                for k in around(v.y, v.x):
                    if k is not None: flagmap[k] |= TRAP if v.flags & 128 else ZONE
    file = [de]; cost[de] = 0
    for k in file:
        for q in stride(k):
            if not 0 <= q < 4096 or entry[q] == 255: continue
            n = cost[k]+entry[q]
            if n > budget or cost[q] <= n: continue
            cost[q] = n
            if not flagmap[q] & 15: flagmap[q] |= 1; file.append(q)
        flagmap[k] &= ~1
    for k in range(4096): flagmap[k] = flagmap[k] | 0x41 if cost[k] != 255 else 0
    if u:
        for v in j.units():
            if not v.in_play or v.n == u.n or v.aboard: continue
            k = v.cell
            if v.side == j.active_side: flagmap[k] = flagmap[k] & ~5 | BOARDED if flagmap[k] and can_board(j, u, v) else flagmap[k] & 0xB8
            elif allies >> (v.side & 7) & 1: flagmap[k] &= 0xB8
            else:
                flagmap[k] &= 0xC8 if v.flags & 128 else 0x88
                if not v.flags & 128:
                    for q in around(v.y, v.x)[1:]:
                        if q is not None and q & 255 != 255 and flagmap[q] & 1: flagmap[q] |= ATTACK
    flagmap[de] &= ~ZONE; return cost, flagmap


def can_board(j, u, v):
    """Can u board v? A slot of its category, enough vehicles, and terrain where one can get off ($19564, $19534)."""
    f = j.rom[0x2B1F2+34*u.model.i+24] >> 5
    if not f: return False
    slots = j.rom[0x2B1F2+34*v.model.i+16] << 8 | j.rom[0x2B1F2+34*v.model.i+17]; g = next((k for k, a in enumerate(v.model.weapons) if a.type == GLIDER), None)
    if g is not None: slots = slots+0x1041*v.ammo(g) & 0xFFFF
    aboard = [j.rom[0x2B1F2+34*p.model.i+24] >> 5 for _, p in v.hold]
    if max(slots >> z & 7 for z in (0, 3, 6, 9, 12)) <= len(aboard) or (slots >> 3*(f-1) & 7) <= aboard.count(f): return False
    if not v.model.single_piece and v.strength*(2 if v.model.strength < 10 else 1) < u.strength: return False
    return bool(j.rom[0x19C28+6*j.terrain(v.cell)[0]+v.model.transport_class])
