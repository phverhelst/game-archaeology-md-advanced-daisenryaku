"""The rules of Advanced Daisenryaku, rewritten to be read and reused (remake). Each is compared with the game by tests/test_ruleset.py.

    j = State(rom, ram)      rom: the cartridge; ram: the game's 64 KB of memory, modified in place

The tables (units, weapons, terrains) are read from the cartridge; none is copied here.
Vocabulary: a "side" goes from 0 to 7; a "cell" is y * 64 + x; a "unit" holds from 1 to 10 vehicles."""

SIDES, UNITS, MAP, DURABILITY = 0xC800, 0xB000, 0xA000, 0xC900
SUN, CLOUDS, RAIN, STORM, SNOW, BLIZZARD = range(6)
OUT_OF_PLAY = 0xFE                              # y of a unit in reserve ($FE) or absent ($FF)
# kinds of cell: the high four bits of table $19B7C; the low bits give the side (8: neutral)
TOWN, AIRFIELD, CAPITAL, PORT, BRIDGE, WATER = 0x80, 0x90, 0xA0, 0xB0, 0xC0, 0xD0
# the cells of a side are stored in side order from these numbers
CELL_TOWN, CELL_AIRFIELD, CELL_CAPITAL, CELL_PORT = 9, 18, 26, 36
PLAIN, ROUTE, FORT, BROKEN_ROAD, RUINED_TOWN, RUINED_AIRFIELD, RUINED_PORT, BROKEN_RAIL, RUINED_CAPITAL = 1, 3, 46, 48, 51, 52, 53, 56, 68
# equipment: byte 1 of the weapon
DROP_TANK, MATERIALS, GLIDER, SUPPLIES = 0x82, 0x83, 0x84, 0x85


def distance(x, y, X, Y):
    """Distance in cells ($F53A). Odd rows are shifted by half a cell."""
    dx, dy = abs((2*x+(y & 1) & 255)-(2*X+(Y & 1) & 255)), abs(y-Y)
    return dy if dy >= dx else (dx+dy & 255) >> 1


def byte(name, doc=''):
    return property(lambda s: s.m[s.a+name], lambda s, v: s.m.__setitem__(s.a+name, v & 255), doc=doc)


class Model:
    """A 34-byte record, in the cartridge."""
    def __init__(s, rom, i):
        f = rom[0x2B1F2+34*i:0x2B1F2+34*i+34]; s.i = i
        s.speed, s.fuel, s.movement = f[8], f[12], f[13]
        s.air_defence = f[9]
        s.vehicle_price = f[14] << 8 | f[15]
        s.sight, s.strength = f[18] >> 4, f[18] & 15
        s.replacement_draw, s.fuel_price = f[19] >> 5, f[19] & 31
        s.kind = f[22]                              # 0 to 43: bomber 11, aircraft carrier 38, ships 37-41, V-1 42, V-2 43
        s.transport_class, s.target_class = f[23] >> 4, f[23] & 15
        s.base, s.supplier, s.fuel_only = f[24] & 3, f[24] >> 2 & 3, f[24] >> 4 & 1
        s.capture, s.airborne, s.engineers, s.single_piece = (bool(f[25] >> b & 1) for b in (0, 1, 3, 4))
        s.supplies = f[25] >> 6
        s.weapons = [Weapon(rom, f[26+2*j] << 8 | f[27+2*j]) for j in range(4)]


class Weapon:
    def __init__(s, rom, i):
        a = rom[0x30D96+14*i:0x30D96+14*i+14]; s.i, s.type, s.effectiveness, s.rounds, s.price = i, a[1], a[2:7], a[7] & 15, a[8]
        s.reach, s.precision, s.ammo = a[9] >> 4, a[9] & 15, a[10:14]


class Side:
    def __init__(s, m, i): s.m, s.a, s.i = m, SIDES+32*i, i
    @property
    def funds(s): return int.from_bytes(s.m[s.a:s.a+4], 'big')
    @funds.setter
    def funds(s, v): s.m[s.a:s.a+4] = (v & 0xFFFFFFFF).to_bytes(4, 'big')
    @property
    def first_slot(s): return ((s.m[s.a+6] << 8 | s.m[s.a+7])-UNITS)//24          # index of its first unit
    slots = byte(8); team = byte(9, '0 absent, 1 player, 2 computer'); allies = byte(11, 'one bit per side, itself included')
    y = byte(12); x = byte(13); nation = byte(15); auto = byte(24)


class Unit:
    """24 bytes in memory."""
    def __init__(s, state, n): s.j, s.m, s.n, s.a = state, state.m, n, UNITS+24*n
    y = byte(0); x = byte(1); status = byte(4); fuel = byte(5); experience = byte(14); side = byte(15); flags = byte(16)
    @property
    def model(s): return s.j.model(s.m[s.a+2] << 8 | s.m[s.a+3])
    @property
    def in_play(s): return s.y < OUT_OF_PLAY
    @property
    def strength(s): return s.status & 15
    @strength.setter
    def strength(s, v): s.status = s.status & 0xF0 | v & 15
    @property
    def loadout(s): return s.flags >> 5 & 3
    @property
    def cell(s): return (s.y & 63)*64+s.x
    def ammo(s, k): return s.m[s.a+6+k]
    def weapon(s, k):
        """Slot -1 does not exist: the computer uses it by mistake when it attacks without a useful weapon (bug `hidden`). The game then reads
        the unit's abilities as a weapon number, and takes away fuel instead of ammunition."""
        if k >= 0: return s.model.weapons[k]
        f = 0x2B1F2+34*s.model.i; return Weapon(s.j.rom, s.j.rom[f+24] << 8 | s.j.rom[f+25])
    def set_ammo(s, k, v): s.m[s.a+6+k] = v & 255
    @property
    def hold(s):
        """The units aboard: (slot, unit)."""
        return [(k, s.j.unit(s.j.side(s.side).first_slot+s.m[s.a+10+k])) for k in range(4) if s.m[s.a+10+k] < 128]
    def gain(s, n):
        """Experience is capped at 250 ($DFF8)."""
        s.experience = min(250, s.experience+n)
    def slot_of(s, kind):
        """Slot of the equipment wanted, if there is any left ($D060). Only the first slot of that kind counts."""
        k = next((k for k, a in enumerate(s.model.weapons) if a.type == kind), None)
        return k if k is not None and s.ammo(k) else None
def bit(n, doc):
    def save(s, v): s.status = s.status | 1 << n if v else s.status & ~(1 << n)
    return property(lambda s: bool(s.status >> n & 1), save, doc=doc)
Unit.aboard = bit(4, 'being carried'); Unit.carrying = bit(5, 'carrying someone'); Unit.supplied = bit(6, 'resupplied this turn'); Unit.acted = bit(7, 'has acted')


class State:
    corrections = frozenset()                                                       # see bugs.py; empty: the game as it is
    def fixes(s, name):
        c = s.corrections; return name in (c.get(s.active_side, ()) if isinstance(c, dict) else c)
    def __init__(s, rom, ram):
        s.rom, s.m, s._models = rom, ram, {}
        pairs = lambda a: tuple((d[0], d[1]) for d in zip(*[iter([v-256 if v > 127 else v for v in rom[a:a+12]])]*2))
        s.neighbours = pairs(0xC65A), pairs(0xC666)

    # --- access ------------------------------------------------------------------------------------------
    active_side = property(lambda s: s.m[0xCC17]); weather_now = property(lambda s: s.m[0xCDAA]); ground = property(lambda s: s.m[0xCDAB])
    def model(s, i): return s._models.get(i) or s._models.setdefault(i, Model(s.rom, i))
    def side(s, i): return Side(s.m, i)
    def unit(s, n): return Unit(s, n)
    @property
    def active(s): return s.side(s.active_side)
    def units(s): return (s.unit(n) for n in range(256))
    def army(s, c): return [s.unit(c.first_slot+k) for k in range(c.slots)]
    def on_map_area(s, x, y): return s.m[0xCC20] <= x < s.m[0xCC22] and s.m[0xCC21] <= y < s.m[0xCC23]
    def cell(s, c): return s.m[MAP+c]
    def put(s, c, v): s.m[MAP+c] = v & 255
    def nature(s, c): return s.rom[0x19B7C+(s.cell(c) & 127)]
    def kind(s, c): return s.nature(c) & 0xF0
    def terrain(s, c):
        """Terrain and cost row of a cell, given the state of the ground ($19B26)."""
        v = s.cell(c)
        if v >= 0x45: return 0, 0
        p = 0x2AB3A+12*v+2*s.ground; return s.rom[p+1], s.rom[p]
    def forbidden(s, model, c): return s.rom[0x238FA+60*model.movement+s.terrain(c)[1]] == 255
    def durability_slot(s, c):
        """Durabilities are stored in the order of the buildings on the map ($CA00)."""
        return DURABILITY+sum(v < 0x7F and s.rom[0x19B7C+v] != 0 for v in s.m[MAP:MAP+c])
    def durability(s, c): return s.m[s.durability_slot(c)] if s.nature(c) else 50
    def set_durability(s, c, v):
        if s.nature(c): s.m[s.durability_slot(c)] = v
    # randomness: 32 bits at $FF0020; some rules read the last draw again instead of making a new one
    def draw(s):
        """New draw ($5AF4)."""
        v = int.from_bytes(s.m[0x20:0x24], 'big') or 0x2A6D365A; v = v*41 & 0xFFFFFFFF; low = v & 0xFFFF
        s.m[0x20:0x24] = (((v >> 16)+low & 0xFFFF) << 16 | low).to_bytes(4, 'big')
    @property
    def high(s): return s.m[0x20] << 8 | s.m[0x21]
    @property
    def low(s): return s.m[0x22] << 8 | s.m[0x23]

    # --- start of a side's turn ($899A) -------------------------------------------------------------------
    def start_of_turn(s):
        c = s.active
        # surrounded headquarters: beyond 5 non-allied units less than 5 cells away, a 10% chance per unit of moving out.
        # Passengers count too, and so do the allies of its enemies.
        near = sum(not c.allies >> (u.side & 7) & 1 and distance(c.x, c.y, u.x, u.y) < 5 for u in s.units())
        if near >= 5 and s.high % 10 < near-5: s.move_headquarters(c, elsewhere=True)
        for u in s.army(c):
            u.supplied = False
            if not u.in_play: continue
            u.y &= 127; m = u.model; still = not u.acted; u.acted = False; shelter = s.cell(u.cell)
            at_home = shelter == CELL_AIRFIELD+c.i or shelter == CELL_AIRFIELD-1 and s.fixes('neutral_airfield')
            # a plane that did not act has been circling, except on an airfield that is its own or neutral
            if still and m.airborne and not u.aboard and not at_home and shelter != CELL_AIRFIELD-1: u.fuel = max(0, u.fuel-(m.speed+1)//2)
            # drop tank: 15 as soon as that much is missing
            if (m.fuel-u.fuel & 255) >= 15 and (k := u.slot_of(DROP_TANK)) is not None: u.fuel += 15; u.set_ammo(k, u.ammo(k)-1)
            # dry: the plane crashes, even when parked on a neutral airfield
            if m.airborne and not u.aboard and not at_home and not u.fuel: s.remove(u)
    def remove(s, u):
        """The unit disappears with all its passengers ($E842)."""
        aboard = u.hold; u.y = 255
        for _, p in aboard: s.remove(p)
    def thaw(s):
        """When the day changes, a unit whose cell has become impassable and dangerous (water) is lost ($8E26)."""
        for u in s.units():
            if u.in_play and not u.aboard and s.forbidden(u.model, u.cell) and s.rom[0x19BC4+s.terrain(u.cell)[0]]: s.remove(u)

    # --- what can be seen ($12776, $126E4) -----------------------------------------------------------------
    def sight_range(s, u):
        m = u.model; r = m.sight
        if m.airborne and s.weather_now != SUN: r = 1
        if 37 <= m.kind <= 41 and s.weather_now in (STORM, BLIZZARD): r = 1
        return r
    def seen_cells(s):
        """Cells seen by the active side and its allies: 1 cell around buildings, the sight of each unit not being carried."""
        amis = s.active.allies; seen_ones = set()
        def see(x, y, r): seen_ones.update(Y*64+X for Y in range(max(0, y-r), min(64, y+r+1)) for X in range(max(0, x-r-1), min(64, x+r+2)) if s.on_map_area(X, Y) and distance(x, y, X, Y) <= r)
        for c in range(4096):
            n = s.nature(c)
            if n and n & 15 != 8 and amis >> (n & 15) & 1: see(c & 63, c >> 6, 1)
        for u in s.units():
            if u.in_play and amis >> (u.side & 7) & 1 and not u.aboard: see(u.x, u.y, s.sight_range(u))
        return seen_ones
    def fog(s):
        """Spotting level ($128FE): 0 none, 1 for everyone, 2 for the player only, 3 for the computer only."""
        n = s.m[0xCC27]
        return False if s.m[0xCDE6] or not n else n == 1 or s.active.team == (1 if n == 2 else 2)

    # --- alliances and elimination ---------------------------------------------------------------------------
    def break_alliance(s, other):
        """Attacking, bombing or capturing from an ally breaks the alliance on both sides ($B540)."""
        if other < 8 and other != s.active_side: s.active.allies &= ~(1 << other); s.side(other).allies &= ~(1 << s.active_side)
    def all_allied(s):
        """Are only mutually allied sides left? That is the end of the game ($B80A)."""
        common = 255
        for i in range(8):
            c = s.side(i)
            if c.team & 128 or not c.team: continue
            common &= c.allies
            if not common: return False
        return True
    def move_headquarters(s, c, elsewhere):
        """The capital nearest to the headquarters; when equal, the first on the map ($B56A). `elsewhere`: the headquarters moves there."""
        options = [(distance(k & 63, k >> 6, c.x, c.y), k) for k in range(4096) if s.cell(k) < 128 and s.nature(k) == CAPITAL+c.i]
        options = [q for q in options if q[0] or not elsewhere]
        if options and elsewhere: k = min(options)[1]; c.x, c.y = k & 63, k >> 6
        return bool(options)
    def eliminate(s, c, winner):
        """A side without a capital disappears; its buildings go to the winner, or become neutral if it was a bomb (None) ($B616)."""
        for k in range(4096):
            n = s.nature(k)
            if s.cell(k) < 128 and n and n & 15 == c.i:
                table = 0xB4FE if winner is not None else 0xB502; s.put(k, s.rom[table+(n >> 4 & 7)]+(winner if winner is not None else -1))
        c.team = 0; c.x = c.y = 255
        for u in s.army(c): u.y = 255

    # --- finishing an action ($C706) -------------------------------------------------------------------------
    def finish(s, u, fuel_before):
        s.minimum_flight(u, fuel_before); s.carry_along(u); u.acted = True
    def minimum_flight(s, u, before):
        """A plane that acts burns at least half its speed ($C9C2)."""
        half = (u.model.speed+1)//2
        if u.model.airborne and (before-u.fuel & 255) < half: u.fuel = max(0, before-half)
    def carry_along(s, u):
        """Passengers follow their transport ($C766)."""
        for _, p in u.hold: p.y, p.x = u.y, u.x; s.carry_along(p)

    # --- capturing ($B3FA) -----------------------------------------------------------------------------------
    def do_capture(s, u):
        k = u.cell; n = s.nature(k)
        if n & 15 < 8: s.break_alliance(n & 15)
        force = s.low % 6+5+s.rom[0xB506+u.model.air_defence//5]; damage = min(force*u.strength, s.durability(k)); left_over = s.durability(k)-damage
        u.gain(force)
        if left_over: s.set_durability(k, left_over)
        else:
            s.set_durability(k, 20); s.put(k, s.rom[0xB4FE+(n >> 4 & 7)]+s.active_side); loser = None
            if n & 0x70 == 0x20 and not s.move_headquarters(s.side(n & 15), elsewhere=False): loser = s.side(n & 15)
            else: loser = next((s.side(i) for i in range(8) if (s.side(i).y, s.side(i).x) == (u.y, u.x)), None)
            if loser:                                                           # it was a headquarters: 150 more experience
                u.gain(150)
                if not s.move_headquarters(loser, elsewhere=True): s.eliminate(loser, s.active_side)
        s.finish(u, u.fuel)

    # --- merging ($E88C) -------------------------------------------------------------------------------------
    def can_merge(s, u, v): return v.n != u.n and v.in_play and not v.aboard and not v.carrying and distance(u.x, u.y, v.x, v.y) <= 1 and v.model.i == u.model.i
    def merge(s, u, v, towards_self=True, hidden=False, before=None):
        """v gives its vehicles to u, or the reverse. `before`: u's fuel before its move. The receiver takes the weighted average, rounded to the nearest.
        Game bug: in a hidden turn ($CDD2), the average is skipped and the receiver keeps its own values."""
        if not v.acted and v.model.airborne: v.fuel = max(0, v.fuel-(v.model.speed+1)//2)
        s.minimum_flight(u, u.fuel if before is None else before); taken, giver = (u, v) if towards_self else (v, u)
        a, d = taken.strength, min(giver.strength, max(0, u.model.strength-taken.strength)); n = a+d
        if d and (not hidden or s.fixes('merging')):
            for k in (5, 14, 6, 7, 8, 9): s.m[taken.a+k] = (s.m[taken.a+k]*a+s.m[giver.a+k]*d+n//2)//n
        # the computer can merge a unit with itself (see passes.py): the game works on two copies and keeps u's
        if u.n == v.n: u.strength = n if towards_self else a-d
        else: taken.strength, giver.strength = n, giver.strength-d
        for w in (u, v):
            w.acted = True
            if not w.strength: w.y = 255

    # --- resupplying ($E686, $E720, $E3C2) ---------------------------------------------------------------------
    def base(s, u):
        """Where the unit resupplies: ('base', None), ('ship', n), ('truck', n) or None."""
        if u.aboard: return ('ship', None) if u.model.airborne else None         # a plane aboard an aircraft carrier
        t = s.cell(u.cell)-s.active_side
        if t in ((CELL_TOWN, CELL_CAPITAL), (CELL_TOWN, CELL_CAPITAL), (CELL_AIRFIELD,), (CELL_PORT,))[u.model.base]: return 'base', None
        return s.supplier(u)
    def supplier(s, u):
        """The first suitable neighbouring truck or ship. A truck must carry supplies and not be carried itself;
        the unit must be able to get off on its cell (a plane in flight cannot)."""
        for v in s.army(s.active):
            if not v.in_play or v.n == u.n or distance(u.x, u.y, v.x, v.y) > 1: continue
            if not v.model.supplies or v.model.supplies != u.model.supplier: continue
            if v.model.supplies == 2: return 'ship', v
            if v.aboard or v.slot_of(SUPPLIES) is None: continue
            return ('truck', v) if s.can_get_off(u) else None
    def can_get_off(s, u):
        """A glider, or terrain that suits its class ($C444)."""
        return u.slot_of(GLIDER) is not None or bool(s.rom[0x19C28+6*s.terrain(u.cell)[0]+u.model.transport_class])
    def resupply_unit(s, u, where):
        """Fuel, ammunition, then replacements (at the base only). Returns true if fuel and ammunition are full."""
        source, v = where; m = u.model; c = s.active; full = True; n = 1 if m.single_piece else u.strength
        # a truck pays with its load: supplies × trucks; it gains 2 experience per unit served
        purse = v.strength*v.ammo(0) if source == 'truck' else c.funds
        if source == 'truck' and not u.supplied: v.gain(2)
        per_litre = m.fuel_price*n; taken = 0
        while u.fuel+taken != m.fuel:
            if ((taken+1)*per_litre+19)//20 > purse: full = False; break
            taken += 1
        u.fuel += taken; purse -= (taken*per_litre+19)//20
        if not (source == 'truck' and m.fuel_only):
            # ammunition: the game refunds the old rounds, then buys everything back
            purse += (sum(u.ammo(k)*m.weapons[k].price for k in range(4))*n+9)//10; price = 0
            for k, a in enumerate(m.weapons):
                q = 0
                while q != a.ammo[u.loadout]:
                    if (price+a.price*n+9)//10 > purse: full = False; break
                    q += 1; price += a.price*n
                u.set_ammo(k, q)
            purse -= (price+9)//10
        if source == 'base':
            s.draw(); missing = m.strength-u.strength
            if not u.supplied and missing and m.replacement_draw:
                for _ in range(min(missing, s.high % m.replacement_draw+1)):
                    if m.vehicle_price > purse: break
                    purse -= m.vehicle_price; u.strength += 1; u.supplied = True
        if source == 'truck': v.set_ammo(0, purse//v.strength)
        else: c.funds = purse
        # at the base, if money ran short, a neighbouring supplier completes
        if source == 'base' and not full and (w := s.supplier(u)): full = s.resupply_unit(u, w)
        return full

    # --- works ($BF24, $BF66) ----------------------------------------------------------------------------------
    PRICES = dict(reinforce=10, fort=400, remove_fort=100, rail=150, remove_rail=100, bridge=300, route=100, rebuild=500)
    def possible_works(s, u):
        """The 工事 menu, according to the cell occupied ($B88C). The bridge can always be chosen; it needs a neighbouring water cell."""
        k = u.cell; t = s.cell(k) & 127; n = s.nature(k); russian = s.active.nation == 2; out = {'bridge'}
        if n and (n & 0xF0 == BRIDGE or n & 15 == s.active_side): out.add('reinforce')
        out |= {q for q, l in dict(fort=(PLAIN,), remove_fort=(FORT,), route=(BROKEN_ROAD,), rebuild=(RUINED_TOWN, RUINED_CAPITAL, RUINED_AIRFIELD, RUINED_PORT),
                                   rail=(BROKEN_RAIL, 54, 57, 58) if russian else (BROKEN_RAIL, 55, 59, 60), remove_rail=(55,) if russian else (54,)).items() if t in l}
        return out
    def works(s, u, what, where=None, portions=None):
        """False if funds are short. `where`: the water cell of the bridge. `portions`: reinforcement in steps of 5 points, one per vehicle at most."""
        c = s.active; k = where if what == 'bridge' else u.cell; t = s.cell(k)
        if c.funds < s.PRICES[what]: return False
        if what == 'reinforce':
            possible = [i for i in range(1, u.strength+1) if s.durability(k)+5*i < 255 and 10*i <= c.funds]; i = min(portions or 99, len(possible))
            if not i: return False
            u.gain(i); c.funds -= 10*i; s.set_durability(k, min(250, s.durability(k)+5*i))
        else:
            c.funds -= s.PRICES[what]; russian = c.nation == 2
            if what == 'rail': v = ({57: 59, 58: 60} if russian else {59: 57, 60: 58}).get(t, 55 if russian else 54)       # the Russian gauge differs: laying track also converts the other one
            elif what == 'bridge': v = ({49: 44, 50: 45, 61: 59, 62: 60} if russian else {49: 44, 50: 45, 61: 57, 62: 58})[t]
            elif what == 'rebuild': v = c.i+{RUINED_TOWN: CELL_TOWN, RUINED_CAPITAL: CELL_CAPITAL, RUINED_AIRFIELD: CELL_AIRFIELD}.get(t, CELL_PORT)
            else: v = dict(fort=FORT, remove_fort=PLAIN, remove_rail=BROKEN_RAIL, route=ROUTE)[what]
            s.put(k, v)
            if what == 'rebuild': s.set_durability(k, 50)
            # game bug: the 50 points of a bridge go to the building under the engineers. True for the computer; for a player they are lost
            if what == 'bridge': s.set_durability(k if s.fixes('bridge') else u.cell, 50)
        u.set_ammo(0, u.ammo(0)-1); u.fuel = max(0, u.fuel-10); s.finish(u, u.fuel); return True

    # --- boarding and unloading --------------------------------------------------------------------------------
    def board(s, u):
        """The unit is already on the transport's cell ($BFC6)."""
        t = next(v for v in s.units() if (v.y, v.x) == (u.y, u.x) and not v.aboard and v.n != u.n); u.aboard = True; t.carrying = t.acted = True
        for k in range(4):
            if s.m[t.a+10+k] > 127: s.m[t.a+10+k] = u.n-s.side(u.side).first_slot; break
        s.finish(u, u.fuel)
    def can_unload(s, t, p, x, y):
        """($C062, $C10A) The transport must be able to open here, and the neighbouring cell be vacant and passable."""
        k = y*64+x; terrain = s.terrain(k)[0]; glider = t.slot_of(GLIDER) is not None
        if t.model.kind == 39 and s.weather_now in (STORM, BLIZZARD) or glider and s.weather_now >= RAIN or not s.can_get_off(t): return False
        if any(v.in_play and not v.aboard and (v.y, v.x) == (y, x) for v in s.units()) or terrain in (10, 11): return False
        return not (glider and not s.rom[0xC1D8+terrain] and not (s.fixes('glider_g2') and s.kind(k) == AIRFIELD)) and not s.forbidden(p.model, k)
    def unload(s, t, p, x, y):
        """The passenger has acted; a glider is spent even if it was not needed ($C246)."""
        k = next(k for k, v in t.hold if v.n == p.n); p.x, p.y, p.aboard, p.acted = x, y, False, True
        if p.carrying: s.carry_along(p)
        s.m[t.a+10+k] |= 128
        if not t.hold: t.carrying = False
        if (g := t.slot_of(GLIDER)) is not None and not (s.fixes('glider') and s.rom[0x19C28+6*s.terrain(t.cell)[0]+t.model.transport_class]): t.set_ammo(g, t.ammo(g)-1)
        t.acted = True

    # --- firing from afar ------------------------------------------------------------------------------------
    def salvo_chance(s, u, weapon, d, storm=True):
        """Chance in 100 that the salvo lands on the right cell."""
        return weapon.precision*10-5*(d-2)+u.experience//10-(20 if storm and s.weather_now in (STORM, BLIZZARD) else 0)
    def scatter(s, x, y):
        """A missed salvo lands on one of the six neighbours, at random; drawn again if off the map ($DA5C)."""
        while True:
            s.draw(); dx, dy = s.neighbours[y & 1][s.high % 6]
            if s.on_map_area(x+dx & 255, y+dy & 255): return x+dx, y+dy
    def fire_from_afar(s, u, place, target):
        """The unit actually hit, or None ($D6B2, $DB0A). A scattered salvo strikes anyone, friends included, unless the weapon can do nothing to it."""
        a = u.weapon(place); u.set_ammo(place, u.ammo(place)-1)
        if s.low % 100 < s.salvo_chance(u, a, distance(u.x, u.y, target.x, target.y)): return target
        x, y = s.scatter(target.x, target.y); v = next((v for v in s.units() if (v.y, v.x) == (y, x) and not v.aboard), None)
        return v if v and a.effectiveness[v.model.target_class] else None
    def launch_v2(s, u, place, k):
        """True if the rocket arrives; otherwise it falls beside without destroying anything ($B236). Weather makes no difference."""
        return s.low % 100 < s.salvo_chance(u, u.model.weapons[place], distance(u.x, u.y, k & 63, k >> 6), storm=False)
    def raze(s, x, y, r):
        """Atomic bomb: the terrain within the radius ($B126), in the game's order, from the large ring to the small one.
        A capital stays standing, with no durability; whatever has no ruin does not change.
        Oddities: at an even distance, the cells exactly above and below are razed twice (forest, plain, crater);
        and a capital already in ruins leaves the list of buildings, which shifts the durability of all the following ones by one."""
        cells = [y*64+x]+[k for n in range(r, 0, -1) for k in s.ring(x, y, n)]; kept_ones = {k: s.durability(k) for k in range(4096) if s.nature(k)} if s.fixes('durabilities') else {}
        for k in dict.fromkeys(cells) if s.fixes('double_blast') else cells:
            ruin = s.rom[0xAFFA+s.cell(k)]
            if ruin < 128:
                if s.kind(k) == CAPITAL: s.set_durability(k, 0)
                else: s.put(k, ruin)
        for k, v in kept_ones.items():
            if s.kind(k) != CAPITAL or k not in cells: s.set_durability(k, v)
    def ring(s, x, y, n):
        """The cells at distance n, in the order of $1287E; dx counts half cells."""
        stride = [(2*n, 0), (-2*n, 0)]; dx, dy = 2*n, 0
        while True:
            dy += 1; dx -= 1; stride += [(dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)]
            if dy >= dx: break
        while (dx := dx-2) >= 0: stride += [(dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)]
        for dx, dy in stride:
            X, Y = 2*x+(y & 1)+dx >> 1, y+dy
            if s.on_map_area(X, Y): yield Y*64+X

    # --- taking a unit out of reserve ($101A8, $105A4) ------------------------------------------------------------
    def bases_here(s, x, y):
        """Kinds of base (0 and 1 on the ground, 2 airfield, 3 port) usable on this cell, less than 6 cells from the headquarters."""
        c = s.active; d = distance(x, y, c.x, c.y); k = y*64+x; t = s.cell(k)-c.i & 255
        if d >= 6: return set()
        out = set()
        if d < 2 and s.terrain(k)[0] not in s.rom[0x10234:0x10234+s.rom[0x10234:0x10260].index(255)] or t in (CELL_TOWN, CELL_CAPITAL): out |= {0, 1}
        if t == CELL_AIRFIELD: out.add(2)
        if t == CELL_PORT: out.add(3)
        return out

    # --- 全自動, automatic play ($11428) --------------------------------------------------------------------------
    def automatic_refuels(s):
        for u in s.army(s.active):
            if u.in_play and not u.acted and not u.supplied and (where := s.base(u)):
                before = bytes(s.m[u.a:u.a+24])
                if s.resupply_unit(u, where) and s.m[u.a:u.a+24] != before: u.supplied = True
    def automatic_captures(s):
        """Never takes an ally's town."""
        for u in s.army(s.active):
            if u.in_play and not u.acted and not u.aboard and u.model.capture and s.takeable(u.cell): s.do_capture(u)
    def takeable(s, k):
        n = s.nature(k); return n >> 4 in (8, 9, 10, 11) and (n & 15 == 8 or n & 15 != s.active_side and not s.active.allies >> (n & 15) & 1)
    def automatic_works(s):
        """Reinforces the town or capital occupied; nothing else."""
        for u in s.army(s.active):
            if u.in_play and not u.acted and not u.aboard and u.slot_of(MATERIALS) is not None and s.cell(u.cell)-s.active_side in (CELL_TOWN, CELL_CAPITAL): s.works(u, 'reinforce')

    # --- 行軍, the march towards a distant goal ($11652) --------------------------------------------------------------
    def march_step(s, departure, way, reached, stop, goal, held=(), route=None):
        """`way`: the cells from the departure (excluded) to the goal, the shortest one regardless of reach. `reached`: cells in reach this turn;
        `stop`: cells where the unit can end; `held`: cells in reach occupied by a friendly unit and next to an enemy;
        `route(k)`: the cells from the departure (excluded) to k, by this turn's shortest path. Returns (arrival cell, march over).
        Game bug ($1170C): a held cell is taken for a possible step. The unit then falls back from it, but along this turn's route,
        which may differ from the way; and if that cell is the goal, the march believes it is over."""
        n = next((i for i, k in enumerate(way) if k not in reached), len(way)); held = () if s.fixes('march') else held
        step = next((k for k in reversed(way[:n]) if k in stop or k in held), departure); finished = n == len(way) and (goal in stop or goal in held)
        if step not in held: return step, finished
        return next((k for k in reversed(route(step)) if k in stop), departure), finished

    # --- what the menu offers a unit ($AA2A) ---------------------------------------------------------------------------
    def commands(s, u):
        m = u.model; out = set()
        if m.capture: out.add('do_capture')
        if m.engineers: out.add('works')
        if not m.single_piece and not u.carrying: out.add('merge')
        if u.carrying: out.add('take_off' if m.kind == 38 else 'unload')       # on an aircraft carrier, the plane takes off again and acts at once
        if m.kind in (11, 42, 43): out.add('bomb')
        return out
