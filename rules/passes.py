"""The computer's other passes, rewritten from $19E7A and compared with the game by tests/test_passes.py.

Each pass has two stages: score the 4,096 cells, then pick the best one among those it can reach.
A method receives a unit and returns the deed decided, or None:
    ('go', cell)         then the possible next deed: ('works', …), ('bomb', cell), ('board', cell), ('merge', unit, direction), ('drop', cell)
    ('stay',)            has ended its turn on the spot
    ('remove',)          taken out of the game
    ('loadout', n)       changes loadout and refills its ammunition
`distant`: the pass looks several turns ahead; the deed is then ('walk', cell)."""
from computer import *

FORTS = (0x40, 0x41)                                            # fort terrains


class Strategy(Buyer):
    def __init__(s, state, catalogue=None, without_land=False, second=1):
        super().__init__(state, catalogue, without_land); s.second = second; s.trace = []; s.covered = bytearray(4096)
        s.landing = state.m[0x858], state.m[0x859]                                  # goal of the last landing, kept from one turn to the next

    # --- helpers --------------------------------------------------------------------------------------------------------------
    def playable(s, u):
        """In play, not yet acted; when aboard, only a plane whose carrier has not acted ($1F70A)."""
        if not u.in_play or u.acted: return False
        if not u.aboard: return True
        return u.model.airborne and (t := s.bearer(u)) is not None and not t.acted
    def bearer(s, u): return next((t for t in s.j.army(s.side) if any(s.j.m[t.a+10+k] == u.n-s.side.first_slot for k in range(4))), None)
    def sheet(s, m): return s.j.rom[0x2B1F2+34*m.i:0x2B1F2+34*m.i+34]
    def room_aboard(s, m): f = s.sheet(m); return f[16] << 8 | f[17]
    def category(s, m): return s.sheet(m)[24] >> 5                                 # 1 to 5; 5: infantry and towed guns
    def order(s, u): return s.j.m[u.a+22]
    def give_order(s, u, n): s.j.m[u.a+22] = n
    def take(s, u): p = 0xFFFF0000 | u.a; s.j.m[0xCD0C:0xCD10] = p.to_bytes(4, 'big')
    def in_hand(s):
        """The unit taken last. A few of the game's distance computations still use it while it is already looking at another unit."""
        return s.j.unit(((s.j.m[0xCD0E] << 8 | s.j.m[0xCD0F])-UNITS)//24)
    def vacant(s, y, x, movement, n): return reach(s.j, y & 63, x & 63, movement, n)
    def own(s, k, *kinds): b = s.building(k); return bool(b and b[0] == s.side.i and (not kinds or b[1] in kinds))
    def on_enemy_or_neutral(s, k): b = s.building(k); return bool(b and not (b[0] < 8 and s.j.side(b[0]).allies & s.side.allies))
    def remove_occupied(s, u, scores):
        """A cell held by a visible unit is worth nothing, except its own ($2026A)."""
        for v in s.j.units():
            if v.in_play and not v.flags & 128 and (v.y, v.x) != (u.y, u.x): scores[v.cell] = 0
        return scores
    def flagmap(s, u, distant, vacant=False):
        """Where it can end ($1EEC8). Far: 250, 32, 64 or 128 points depending on the game's thinking setting."""
        n = int.from_bytes(s.j.rom[0x20776+2*(s.j.m[0xCC16] & 7):0x20778+2*(s.j.m[0xCC16] & 7)], 'big') if distant else min(u.model.speed, u.fuel)
        return reach(s.j, u.y & 63, u.x, u.model.movement, n, None if distant and vacant else u)[1]
    def choose(s, u, role, scores, distant, vacant=False):
        flagmap = s.flagmap(u, distant, vacant); s.trace.append((role, bytes(scores), bytes(flagmap))); return s.best_cell(scores, flagmap, role)
    def head_for(s, k, distant, *follow_up): return None if k is None else [('walk', k)] if distant else [('go', k), *(follow_up or [('stay',)])]
    def tally(s, c, f): return sum(f(v) for v in s.j.army(c) if v.in_play) if c else 0
    def dice(s): return s.randomness()[1]

    # --- 処分, removing what is useless ($1EA02) ------------------------------------------------------------------------------------
    def remove_engineers(s, u, distant=0):
        """Engineers with no structure left to work on within reach."""
        if not u.model.engineers: return None
        cost, _ = reach(s.j, u.y & 63, u.x, 11, 250, s.in_hand())
        for k in range(4096):
            q = s.j.rom[0x1C3AA+s.j.terrain(k)[0]]
            if cost[k] == 255 or q == 255: continue
            if q == 7 or s.own(k, TOWN_, CAPITAL_, AIRFIELD_) and not (s.building(k)[1] == AIRFIELD_ and distance(s.side.x, s.side.y, k & 63, k >> 6) < 6) and s.j.durability(k) < 250: return None
        return [('remove',)]
    def remove_dry(s, u, distant=0):
        """Engineers or truck with less than a turn of fuel, no base in reach; it does not look at whose base it is."""
        m = u.model
        if not m.engineers and m.supplies != 1 or u.fuel >= m.speed: return None
        _, flagmap = reach(s.j, u.y & 63, u.x, m.movement, u.fuel, s.in_hand()); t = s.table(0x1BE12, m.transport_class)
        return None if any(flagmap[k] & 1 and s.j.rom[t+s.j.terrain(k)[0]] for k in range(4096)) else [('remove',)]
    def remove_stranded(s, u, distant=0):
        """Almost dry, where no truck can join it, and with no enemy to attack."""
        m = u.model
        if m.airborne or u.fuel >= m.speed: return None
        cost, _ = reach(s.j, u.y & 63, u.x, m.movement, u.fuel, s.in_hand()); t = s.table(0x1BC06, m.transport_class)
        if any(cost[k] != 255 and s.j.rom[t+s.j.terrain(k)[0]] for k in range(4096)): return None
        s.second = 1; return None if s.choose_neighbour(u, u.cell, 1) else [('remove',)]

    # --- 防衛, guarding its capitals ($1EC1C) -----------------------------------------------------------------------------------------
    def kept(s, u): return bool(s.j.rom[0x1EE3E+u.model.kind])
    def secondary_capital(s, k): return s.own(k, CAPITAL_) and (k >> 6, k & 63) != (s.side.y, s.side.x)
    def garrison(s, u, distant=0):
        """It guards its other capitals, never the one where its headquarters is."""
        if not s.kept(u): return None
        s.take(u)
        if s.secondary_capital(u.cell): return [('stay',)]
        scores = bytearray(4096); empties = [k for k in range(4096) if s.secondary_capital(k) and not any(v.in_play and (v.y, v.x) == (k >> 6, k & 63) and s.kept(v) for v in s.j.army(s.side))]
        for k in empties:
            for q in around(k >> 6, k & 63)[1:]:
                if q is not None: scores[q] = 1
        for k in empties: scores[k] = 10
        return s.head_for(s.choose(u, 24, scores, 0), 0, ('attack a neighbour',))

    # --- 武装, choosing the loadout ($1DE92) --------------------------------------------------------------------------------------------
    def can_change(s, u):
        """At the base, or next to a truck that still has supplies ($1DFC8)."""
        t = s.j.terrain(u.cell)[0]; m = u.model; s.truck = None
        if s.own(u.cell) and s.j.rom[s.table(0x1BE12, m.transport_class)+t]: return True
        if not s.j.rom[s.table(0x1BC06, m.transport_class)+t]: return False
        _, here = s.vacant(u.y, u.x, 0, 1); s.truck = next((v for v in s.j.army(s.side) if v.in_play and v.model.supplies & 1 and v.ammo(0) and here[v.cell] & 1), None); return bool(s.truck)
    def there_is(s, u, n): return any(a.ammo[n] for a in u.model.weapons)
    def loadout_for_targets(s, u, read_value=None):
        """0 if it has a target to attack from here, otherwise loadout 1 if there is one ($1E09E). Bug: it looks for a target within reach of another unit,
        the neighbouring truck, or for a torpedo bomber the one that follows the target army in memory."""
        read_value = read_value or s.truck; k = s.choose(u, 23, s.score_targets(u, s.second, False, read_value.model.speed if read_value and not s.j.fixes('speed_read') else None), 0); return 1 if k is None and s.there_is(u, 1) else 0
    def targeted_ships(s): return s.tally(s.target, lambda v: v.model.supplier & 2 and v.model.single_piece)
    def loadout(s, u, distant=0):
        g = u.model.kind
        if not (g <= 5 or g in (7, 8, 11, 25, 32)): return None
        s.take(u)
        if not s.can_change(u): return None
        if g < 4:                                                                       # fighters: bombs if the enemy has few planes
            n = s.loadout_for_targets(u)
            if s.tally(s.target, lambda v: v.model.airborne) < s.side.slots >> 1:
                if n == 1:
                    # bug: the weapon examined is that of the last enemy unit counted, not its own
                    left_over = [v for v in s.j.army(s.target) if v.in_play]; a = (left_over[-1] if left_over and not s.j.fixes('fourth_weapon') else u).model.weapons[3]
                    if not sum(a.effectiveness) & 255 and a.ammo[3] and s.there_is(u, 3): n = 3
                else:
                    if s.there_is(u, 2): n = 2
                    if s.there_is(u, 3): n = n | s.dice() & 1 if n == 2 else 3
        elif g < 6:                                                                     # attack planes: torpedoes, for lack of torpedo bombers
            n = s.loadout_for_targets(u)
            if s.targeted_ships() and not s.n(7)+s.n(8): n = 3
        elif g < 9: n = s.loadout_for_targets(u, s.j.unit(s.target.first_slot+s.target.slots)) if s.targeted_ships() else 3             # torpedo bombers
        elif g == 11:                                                                   # bomber: one time in four, if under attack
            near = s.tally(s.target, lambda v: not v.model.airborne and distance(s.side.x, s.side.y, v.x & 63, v.y & 63) < 20)
            if s.side.slots >> 2 >= near or s.dice() & 3 or not s.there_is(u, 1): return None
            n = 1
        else: n = int(s.tally(s.target, lambda v: v.model.kind == 15 and distance(u.x, u.y & 63, v.x & 63, v.y & 63) < 10) >= 5)   # flak: armour-piercing shells if five tanks are approaching
        return [('loadout', n)] if s.there_is(u, n) else None

    # --- 工事, works ($1BF56) ----------------------------------------------------------------------------------------------------------
    BRIDGE_ORDER, SITE, ROAD_BRIDGE = 13, 0x31, 0x2C
    def score_works(s, u):
        """Rebuild first; otherwise reinforce: capital 9, town 8, airfield 2 away from the headquarters. On the spot, 10: it finishes what it started."""
        scores = bytearray(4096)
        for k in range(4096):
            t = s.j.terrain(k)[0]; q, worth = s.j.rom[0x1C3AA+t], s.j.rom[0x1C346+t]
            if q == 7 or q == 0 and s.own(k) and s.j.durability(k) < 250 and not (worth == 2 and distance(s.side.x, s.side.y, k & 63, k >> 6) < 6): scores[k] = worth
        if scores[u.cell]: scores[u.cell] = 10
        return scores
    def score_bridges(s):
        """The surroundings of the bridges to build, scored higher the more they shorten the way between the two capitals.
        It acts as if the destroyed bridges were standing, and as if the standing ones were destroyed."""
        m = s.j.m; before = bytes(m[MAP:MAP+4096]); m[MAP:MAP+4096] = bytes({s.SITE: s.ROAD_BRIDGE, s.ROAD_BRIDGE: s.SITE}.get(c, c) for c in before)
        a, _ = s.vacant(s.target.y, s.target.x, 5, 250); b, _ = s.vacant(s.side.y, s.side.x, 5, 250); scores = bytearray(4096)
        for k in range(4096):
            if s.j.cell(k) == s.ROAD_BRIDGE:
                d = a[k]+b[k]; n = 255-(d if d < 256 else 250)
                if n:
                    for y, x in s.neighbours(k >> 6, k & 63):
                        if 0 <= y < 64 and 0 <= x < 64: q = y*64+x; scores[q] = max(scores[q], min(255, n+s.protection(q)))
        m[MAP:MAP+4096] = before; return scores
    def engineers(s, u, distant=0):
        if not u.model.engineers or not u.ammo(0): return None
        s.take(u)
        if s.order(u) == s.BRIDGE_ORDER:                                                  # it waits at the water's edge
            for y, x in s.neighbours(u.y & 63, u.x):
                if s.j.rom[0x1C346+s.j.terrain((y & 63)*64+(x & 63))[0]] == 5: s.give_order(u, 0); return [('works', 'bridge', (y & 63)*64+(x & 63))]
            return None
        k = s.choose(u, 13, s.score_works(u), distant)
        if k is not None:
            if distant or k != u.cell: return s.head_for(k, distant)
            return [('works', {0: 'reinforce', 7: 'rebuild'}[s.j.rom[0x1C3AA+s.j.terrain(k)[0]]], k)]
        k = s.choose(u, 13, s.score_bridges(), distant); return s.head_for(k, distant, ('stay',), ('wait at the bridge', k))

    # --- 爆撃, bombing ($1C94A) -----------------------------------------------------------------------------------------------------------
    def bombing(s, u, distant=0):
        """A capital 250; port 1, airfield 2, town 3: distance does not count."""
        if not s.armed_bomber(u) or s.j.weather_now > CLOUDS: return None
        s.take(u); scores = bytearray(4096)
        for k in range(4096):
            b = s.building(k)
            if b and b[0] < 8 and b[0] != s.side.i and not s.j.side(b[0]).allies & s.side.allies: scores[k] = 255 if k == u.cell else 250 if b[1] == CAPITAL_ else b[1]
        k = s.choose(u, 7, s.remove_occupied(u, scores), distant)
        return [('bomb', k)] if k == u.cell and not distant else s.head_for(k, distant, ('bomb', k))

    # --- 移動, the suppliers ($1C62A) ---------------------------------------------------------------------------------------------------------
    def score_needs(s, u):
        """Around each unit that needs it and has not already been served. The degree of need is computed, then erased: distance alone decides."""
        scores = bytearray(4096)
        for v in s.j.army(s.side):
            m = v.model; t = s.j.terrain(v.cell)[0]
            if not v.in_play or v.supplied or v.aboard or s.own(v.cell) and s.j.rom[s.table(0x1BE12, m.transport_class)+t]: continue
            if m.supplier != u.model.supplies or not s.j.rom[s.table(0x1BC06, m.transport_class)+t]: continue
            n = 0
            if not m.fuel_only: n = int((sum(v.ammo(k) for k in range(3)) & 255) < ((sum(a.ammo[v.loadout] for a in m.weapons[:3]) & 255)+2)//3)
            if 2*m.speed & 255 >= v.fuel: n = 22 if m.airborne else 21 if m.supplies & 1 else 20
            if n:
                for q in around(v.y & 63, v.x)[1:]:
                    if q is not None: scores[q] = scores[q]+n & 255
        return bytearray(250-distance(u.x, u.y & 63, k & 63, k >> 6) if n and not s.covered[k] else 0 for k, n in enumerate(scores))
    def supplier_on_the_way(s, u, distant=1):
        """Always in distant view. With 8 supplies or more, it covers 16 points around its goal: the next ones will go elsewhere."""
        m = u.model
        if not m.supplies or u.fuel < 20 or not m.supplies & 2 and not u.ammo(0): return None
        s.take(u); return s.head_for(s.choose(u, 6, s.score_needs(u), 1), 1)
    def cover(s, u, k):
        if u.ammo(0) >= 8:
            cost, _ = s.vacant(k >> 6, k & 63, u.model.movement, 16)
            for q in range(4096):
                if cost[q] != 255: s.covered[q] = 1

    # --- 占領, freeing a town for the infantry ($1D746) -----------------------------------------------------------------------------------------
    def release(s, u, distant=0):
        """An empty infantry transport, sitting on a town to be taken, moves aside at random if a foot soldier is less than 4 cells away."""
        w = s.room_aboard(u.model)
        if not w & 0x7007 or w & 0xFF8 or u.carrying or not s.on_enemy_or_neutral(u.cell): return None
        if not any(s.playable(v) and v.model.capture and distance(u.x, u.y & 63, v.x & 63, v.y & 63) < 4 for v in s.j.army(s.side)): return None
        s.take(u); scores = bytearray(4096)
        for y, x in s.neighbours(u.y & 63, u.x):
            n = s.dice() & 15
            if 0 <= y < 64 and 0 <= x < 64: scores[y*64+x] = n
        return s.head_for(s.choose(u, 12, scores, distant), distant)

    # --- 索敵, reconnaissance ($1D908) -------------------------------------------------------------------------------------------------------------
    def reconnaissance(s, u, distant=1):
        """Light armour always; one fighter in two if it has three of the same kind. They go towards the halfway point, on the enemy side."""
        g = u.model.kind
        if g not in (13, 14) and (s.room_aboard(u.model) or g > 1 or s.n(g) < 3 or not s.dice() & 1): return None
        s.take(u); c = s.target; cost, _ = s.vacant(c.y, c.x, u.model.movement, distance(c.x & 63, c.y & 63, u.x, u.y & 63) >> 1)
        return s.head_for(s.choose(u, 20, bytearray(0 if n == 255 else n for n in cost), 1), 1)

    # --- 乗車, boarding ($1B136) ---------------------------------------------------------------------------------------------------------------------
    WAITS = 5
    def front_zone(s):
        """How many ground units of the target side hold each cell within 6 points, or a third of the distance between the capitals if that is under 12 ($1DC70)."""
        c = s.target; d = distance(c.x & 63, c.y & 63, s.side.x, s.side.y); r = d//3 if d < 12 else 6; scores = bytearray(4096)
        for v in s.j.units():
            if v.in_play and v.side == c.i and not v.flags & 128 and not s.sheet(v.model)[25] & 0x3E:
                _, m = s.vacant(v.y, v.x, 5, r)
                for k in range(4096): scores[k] = scores[k]+(m[k] & 1) & 255
        return scores
    def wants_to_board(s, u):
        m = u.model; w = s.room_aboard(m); y, x = s.landing
        if s.order(u) == s.WAITS: return True
        if distance(x & 63, y & 63, u.x, u.y & 63) < 6: return False                     # it has just got off
        if m.capture:                                                                   # nothing to take within three turns of march
            cost, _ = reach(s.j, u.y & 63, u.x, m.movement, 3*m.speed, s.in_hand()); return not any(cost[k] != 255 and s.on_enemy_or_neutral(k) for k in range(4096))
        if m.airborne or m.kind == ANTITANK: return False
        if s.category(m) == 5: return s.j.terrain(u.cell)[0] not in FORTS and not s.front_zone()[u.cell]
        return distance(s.side.x, s.side.y, u.x, u.y & 63) < 10 and (not w & 0x71FF or u.carrying)
    def boarding(s, u, distant=0):
        if not s.wants_to_board(u): return None
        s.take(u); m = u.model; cost, flagmap = reach(s.j, u.y & 63, u.x, m.movement, 3*m.speed, u); scores = bytearray(4096)
        for k in range(4096):
            if flagmap[k] & BOARDED and (t := s.unit_at(k >> 6, k & 63)) and 3*t.model.speed & 255 < t.fuel: scores[k] = 250-cost[k] & 255
        k = s.choose(u, BOARD, scores, distant); s.give_order(u, s.WAITS); return s.head_for(k, distant, ('board', k))

    # --- 迎え, going to fetch those who are waiting ($1B3B8) ---------------------------------------------------------------------------------------------
    def carried_by_category(s, u): return [sum(s.category(p.model) == c for _, p in u.hold) for c in range(1, 6)]
    def capacities(s, m): w = s.room_aboard(m); return [w >> 3*c & 7 for c in range(5)]
    def one_full_category(s, u):
        """$1CBEE. Bug: without room for infantry and towed guns (category 5), it always believes it is full."""
        c = s.capacities(u.model); return not c[4] and not s.j.fixes('full') or any(q and n >= q for n, q in zip(s.carried_by_category(u), c))
    def loaded_enough(s, u): c = max(s.capacities(u.model)); return len(u.hold) >= (c if c < 3 else 2)      # $1CB58
    def pickup(s, u, distant=0):
        """It goes to the point the passenger reaches at the end of its march, not as close to it as possible.
        Bug: the filter of the terrains where one loads reads the cell number instead of its terrain."""
        m = u.model; w = s.room_aboard(m)
        if not w & 0x7007 or w & 0xFF8 or s.one_full_category(u) or s.loaded_enough(u): return None
        s.take(u); scores = bytearray(4096)
        for v in s.j.army(s.side):
            if not v.in_play or v.aboard or not v.model.capture and s.category(v.model) != 5 or s.order(v) != s.WAITS or u.strength < v.strength: continue
            cost, flagmap = reach(s.j, v.y & 63, v.x, v.model.movement, min(v.model.speed, v.fuel), u)
            for k in range(4096):
                if flagmap[k] & 1 and cost[k] != 255: scores[k] = max(scores[k], cost[k])
        t = s.table(0x1BC06, m.transport_class)
        for k in range(4096):
            if not s.j.rom[t+(s.j.terrain(k)[0] if s.j.fixes('wharf') else s.j.cell(k))]: scores[k] = 0
        return s.head_for(s.choose(u, 4, scores, distant), distant)

    # --- 揚陸, landing from the sea ($1CE2C) -------------------------------------------------------------------------------------------------------------------
    def aim_at(s, u): s.j.m[u.a+20], s.j.m[u.a+21] = s.target.y, s.target.x
    def naval_landing(s, u, distant=0):
        m = u.model
        if not s.room_aboard(m) & 0x71F8 or not m.supplier & 2: return None
        if not u.carrying:                                                                   # to the farthest port, less than 10 points from its capital
            s.take(u); cost, _ = s.vacant(s.side.y, s.side.x, 5, 10); scores = bytearray(c if c < 10 and (b := s.building(k)) and b[1] == PORT_ else 0 for k, c in enumerate(cost))
            if scores[u.cell]: scores[u.cell] = 250
            return s.head_for(s.choose(u, 9, scores, distant), distant)
        if distance(s.side.x, s.side.y, u.x, u.y & 63) < 10 and s.j.rom[0x1D3D6+s.j.terrain(u.cell)[0]] and not s.one_full_category(u) and not s.loaded_enough(u): return None
        s.take(u); s.aim_at(u); c = s.target; s.landing = c.y, c.x; s.j.m[0x858], s.j.m[0x859] = c.y, c.x
        _, flagmap = s.vacant(c.y, c.x, 11, 60); held_cells = {v.cell for v in s.j.units() if v.in_play}; scores = bytearray(4096)
        for k in range(4096):
            if flagmap[k] & 1 and k not in held_cells:
                for q in around(k >> 6, k & 63)[1:]:
                    if q is not None: scores[q] += 2
        scores = bytearray(250-distance(c.x & 63, c.y & 63, k & 63, k >> 6) if n >= 2 else n for k, n in enumerate(scores)); k = s.choose(u, 8, scores, distant)
        return None if k is None or not distant and s.j.weather_now in (STORM, BLIZZARD) else s.head_for(k, distant, ('drop', k))

    # --- 輸送, carrying by plane ($1CAB6) -------------------------------------------------------------------------------------------------------------------------
    def air_transport(s, u, distant=0):
        m = u.model
        if not m.airborne or not s.room_aboard(m) & 0x7FFF: return None
        if not u.carrying:
            s.take(u); return s.head_for(s.choose(u, 15, bytearray(int(bool((b := s.building(k)) and b[1] == AIRFIELD_ and distance(s.side.x, s.side.y, k & 63, k >> 6) < 6)) for k in range(4096)), distant), distant)
        if not s.one_full_category(u) and not s.loaded_enough(u): return None
        s.take(u); s.aim_at(u); _, flagmap = s.vacant(s.target.y, s.target.x, 7, 30); scores = bytearray(4096)
        for k in range(4096):
            if (b := s.building(k)) and b[1] == AIRFIELD_ and flagmap[k] & 1: scores[k] = (s.dice() & 15)+1
        k = s.choose(u, 14, s.remove_occupied(u, scores), distant); return s.head_for(k, distant, ('drop', k))

    # --- 合流, merging ($1C40E) ---------------------------------------------------------------------------------------------------------------------------------------
    def merging(s, u, distant=0):
        m = u.model
        if u.aboard or u.carrying or m.single_piece or u.strength == m.strength: return None
        s.take(u); scores = bytearray(4096); va = lambda v: v.model.i == m.i and v.strength+u.strength <= m.strength
        for v in s.j.army(s.side):
            if v.in_play and not v.aboard and not v.carrying and v.n != u.n and va(v):
                for y, x in s.neighbours(v.y & 63, v.x):
                    if 0 <= y < 64 and 0 <= x < 64: scores[y*64+x] = max(scores[y*64+x], 1+s.protection(y*64+x))
        k = s.choose(u, 16, scores, 0)
        if k is None: return None
        # bug: it does not check that the neighbour found is not itself, seen from its arrival cell, nor that it is not carrying anyone
        v = next((v for y, x in s.neighbours(k >> 6, k & 63) if (v := s.unit_at(y, x)) and v.side == s.side.i and va(v) and not (s.j.fixes('self') and (v.n == u.n or v.carrying))), None)
        return [('go', k), ('merge', v, 0 if s.protection(k) >= s.protection(v.cell) else 1)] if v else None

    # --- 戦場, holding the fort ($1E48C) -------------------------------------------------------------------------------------------------------------------------------
    def hold_line(s, u, distant=1): return [('stay',)] if s.j.rom[0x1E50E+u.model.kind] and s.j.terrain(u.cell)[0] in FORTS else None

    # --- 戦場, the invasion ($1DA42) -------------------------------------------------------------------------------------------------------------------------------------
    def invasion(s, u, distant=1):
        m = u.model; w = s.room_aboard(m); f = s.sheet(m)
        if f[25]: return None
        if w:
            if w & 0xFF8 or not u.carrying: return None
        else:
            # on alert, only the artillery advances. Bug: the effectiveness is read in the unit's record (its name), not in the weapon's
            if s.alert and not (u.ammo(0) and m.weapons[0].reach >= 2 and (any(m.weapons[0].effectiveness[1:]) if s.j.fixes('alert') else f[3] and f[4])) or m.kind in (TANK_DESTROYER, ANTITANK): return None
        s.take(u); _, flagmap = reach(s.j, u.y & 63, u.x, m.movement, 250, u)
        if not any(n and q & 1 for n, q in zip(s.front, flagmap)): return None
        k = s.choose(u, 18, s.front, distant, vacant=True); return None if k is None and not u.carrying else [('advance', k)]

    # --- 鉄道, trains ($1D43A) -------------------------------------------------------------------------------------------------------------------------------------------
    def train(s, u, distant=1):
        m = u.model; w = s.room_aboard(m)
        if not w & 7 or not w & 0x38 or m.airborne or not m.supplier & 1: return None
        if not u.hold:
            s.take(u); cost, _ = s.vacant(u.y, u.x, m.movement, 250); scores = bytearray(4096)
            for k in range(4096):
                if cost[k] != 255 and (d := distance(s.side.x, s.side.y, k & 63, k >> 6)) < 6: scores[k] = (5-d)**2+cost[k] & 255
            return s.head_for(s.choose(u, 11, scores, distant), distant)
        if not s.one_full_category(u) and not s.loaded_enough(u): return None
        s.take(u); cost, _ = s.vacant(s.target.y, s.target.x, 11, 250); k = s.choose(u, 10, bytearray(255-c for c in cost), distant); return None if k is None else [('by train', k)]

    # --- 戦場, following the front ($1E7E8) --------------------------------------------------------------------------------------------------------------------------------
    def follow_path(s, u, distant=1):
        """A truck joins the ground unit farthest from the capital."""
        if not u.model.supplies & 1: return None
        s.take(u); cost, flagmap = s.vacant(s.side.y, s.side.x, 11, 250); far = {}
        for v in s.j.army(s.side):
            if v.in_play and not v.aboard and not v.model.airborne and not v.model.single_piece and flagmap[v.cell] & 1 and cost[v.cell]: far[v.cell] = cost[v.cell]
        ahead, better, sight = None, 0, None
        for k in sorted(far):
            if v := s.unit_at(k >> 6, k & 63):
                sight = v
                if not s.sheet(v.model)[25] and far[k] > better: ahead, better = v, far[k]
        # with no one to follow, the game takes the last unit looked at; if there is none, it reads a position in the table of cells in reach, usually the corner (0, 0)
        if not ahead and s.j.fixes('without_front'): return None
        cap = ahead or sight; y, x = (cap.y, cap.x) if cap else (flagmap[0], flagmap[1])
        _, flagmap = s.vacant(y, x, 7, 5); scores = bytearray(4096)
        for k in range(4096):
            if flagmap[k] & 1: scores[k] = (s.dice() & 15)+s.protection(k) & 255
        # bug: to rule out occupied cells, it advances by 18 bytes instead of 24; it therefore reads askew, and clears cells at random
        for i in range(256):
            a = UNITS+(24 if s.j.fixes('eighteen') else 18)*i; y, x = s.j.m[a], s.j.m[a+1]
            if y == 255 or (i >> 6, i & 63) == (s.side.i, u.n-s.side.first_slot): continue
            k = y*64 & 0xFF00 | y*64+x & 255
            if k < 4096: scores[k] = 0
        return s.head_for(s.choose(u, 19, scores, distant, vacant=True), 1)
