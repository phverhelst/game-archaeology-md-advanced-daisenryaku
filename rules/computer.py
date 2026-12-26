"""The computer's decisions, rewritten to be read and reused. Compared with the game by tests/test_ai.py.

    ai = Computer(state)      state: a State from ruleset.py; the computer plays the active side

A pass scores cells, picks the best one, then acts. Scores are held in one byte, with the accidents that entails.
The cells reached come from the movement computation, written elsewhere: `cost[cell]` (255: out of reach) and `flagmap[cell]`,
a byte whose bit 0 says "can stop there", bit 1 "can board there", bit 2 "can attack from there"."""
from ruleset import *

DO_ATTACK, BOARD = 2, 5                                 # roles that change the permitted cells; the others ask for a plain stop
TANK_DESTROYER, ANTITANK = 18, 29                       # kinds that do not attack after moving


class Computer:
    def __init__(s, state):
        s.j, s.side = state, state.active

    # --- the computer's randomness ($1FB08): sixteen bits of the old seed and sixteen of the new one ---------------------
    def randomness(s):
        former = s.j.high; s.j.draw(); return former, s.j.high

    # --- who is the enemy, which capital to aim for ---------------------------------------------------------------------
    def enemy(s, c): return bool(c.team) and not c.allies & s.side.allies
    def target_capital(s):
        """The enemy capital nearest to its own; when equal, the last side ($20462)."""
        options = [(distance(s.side.x, s.side.y, c.x & 63, c.y & 63), -i) for i in range(8) if s.enemy(c := s.j.side(i))]
        return s.j.side(-min(options)[1]) if options else None

    # --- what is a target worth? ($1ADE6) -------------------------------------------------------------------------------
    def armed_bomber(s, v):
        """$1CA2E. Game bug: the loadout is read in the model's record, so it is always the first one."""
        f = v.loadout if s.j.fixes('loadout_read') else s.j.rom[0x2B1F2+34*v.model.i+16] >> 5 & 3; a = v.model.weapons[0]
        return bool(v.ammo(0) and a.ammo[f] and not any(a.effectiveness) and a.precision)
    def worth(s, v, threat=False):
        """What the target is worth on top of the expected damage. `threat`: infantry within reach of one of its towns. The routine that
        should compute it ($1AEBE) is called nowhere, so this bonus of 40 is never used."""
        d = distance(s.side.x, s.side.y, v.x & 63, v.y & 63); m = v.model; n = 0
        if d < 16:
            n = (16-d)*10
            if d < 2 or d < 6 and s.j.rom[0x22C8C+s.j.terrain(v.cell)[0]] & 15 < 8: n += 10
        if v.carrying: n += 40
        if m.capture: n += 40 if threat else 10
        if s.armed_bomber(v): n += 45
        f = 0x2B1F2+34*m.i
        if (s.j.rom[f+16] << 8 | s.j.rom[f+17]) & 0x71F8 and m.supplier & 2: n += 25          # transport ship
        return n & 255

    # --- should it attack? ------------------------------------------------------------------------------------------------
    def weather_allows(s, u, v):
        """$DE4A."""
        a, b, t = u.model, v.model, s.j.weather_now; foul_weather = t in (STORM, BLIZZARD)
        return not (a.airborne and foul_weather or t and a.airborne != b.airborne or 37 <= a.kind <= 41 and foul_weather)
    def best_attack(s, u, v):
        """(slot, damage) of the best contact weapon, among the first three ($DD82). The product rounds × effectiveness is held in one byte."""
        if not s.weather_allows(u, v): return 0, 0
        place = better = 0; c = v.model.target_class
        for k, a in enumerate(u.model.weapons[:3]):
            if a.reach >= 2 or not u.ammo(k) or 0x1A <= a.type < 0x1D and s.j.ground == 5: continue
            rounds = a.rounds if c else s.j.rom[0x30D96+14*a.i+7] >> 4                          # against a plane, the other half of the byte
            if (n := rounds*a.effectiveness[c] & (0xFFFF if s.j.fixes('byte') else 255)) > better: place, better = k, n
        return place, better
    def preference(s, u, v):
        """Kind against kind table ($22D54): 0 never, 5 always."""
        p = 0x22D54+4*u.model.kind; return s.j.rom[int.from_bytes(s.j.rom[p:p+4], 'big')+v.model.kind]
    def effectiveness(s, weapons, shooter, target, slots):
        """The best effectiveness against this target, ammunition and loadout included ($20022)."""
        return max([a.effectiveness[target.model.target_class & 7] for k, a in enumerate(weapons[:slots]) if shooter.ammo(k) and a.ammo[shooter.loadout] and a.reach < 2 and target.model.target_class & 7 < 5]+[0])
    def exchange(s, u, v):
        """(expected damage, feared retaliation) ($1FFBA).
        Game bug: retaliation is computed with the attacker's weapons, against itself; only the ammunition is the enemy's.
        So the computer does not fear the enemy, it fears itself."""
        sheet = u.model; armure = s.j.rom[0x2B1F2+34*sheet.i+(9 if v.model.airborne else 10)]
        return s.effectiveness(sheet.weapons, u, v, 3), s.effectiveness((v.model if s.j.fixes('retaliation') else sheet).weapons, v, u, 4)*(100-armure & 255)//100 & 255
    def examine(s, u, v):
        """(preference, damage, retaliation) ($1FEE8). The game keeps the result in work memory. Bug: facing a hidden unit, it returns zero damage
        but leaves the preference, the difference in strength and the target of the last enemy examined."""
        m = s.j.m
        if v.flags & 128: return 0 if s.j.fixes('hidden') else m[0x86E], 0, 0
        m[0x86E] = p = s.preference(u, v)
        if not p: return 0, 0, 0
        m[0x848], m[0x849] = 0, abs(u.strength-v.strength); m[0x8BD], m[0x8BE] = v.side, v.n-s.j.side(v.side).first_slot; return p, *s.exchange(u, v)
    def examined(s): return s.j.unit(s.j.side(s.j.m[0x8BD] & 7).first_slot+s.j.m[0x8BE])
    def threatens_town(s, v):
        """Infantry within three turns of one of its buildings ($1AEBE, which the game never calls)."""
        if not v.model.capture: return False
        if not hasattr(s, '_threats'): s._threats = {}
        if (v.n, v.cell) not in s._threats:
            cost, _ = reach(s.j, v.y & 63, v.x, v.model.movement, 3*v.model.speed); s._threats[v.n, v.cell] = any(cost[k] != 255 and s.j.nature(k) >> 4 in (8, 9, 10, 11) and s.j.nature(k) & 15 == s.side.i for k in range(4096))
        return s._threats[v.n, v.cell]
    def value_of(s, u, v, second, ceiling):
        """The score of an attack, or None if it refuses. First pass: only good targets (preference 5, or 4 if it is worth something);
        second pass: all those the table does not forbid.
        `ceiling`: when choosing the cell, the score is capped at 250; in the final choice of the neighbour, the game forgets to do so and it wraps to zero."""
        pref, damage, retaliation = s.examine(u, v)
        if not ceiling:                                                                       # next to a hidden unit, it therefore judges another target
            v = s.examined()
            if not s.best_attack(u, v)[1]: return None
        if not second and pref < 4 or not pref: return None
        worth = s.worth(v, s.j.fixes('infantry') and s.threatens_town(v)); ceiling = ceiling or s.j.fixes('score_wrap')
        if not second and pref == 4:
            if not worth: return None
            n = 0
        else:
            n = damage-retaliation//3
            if not damage or n < 0: return None
        n += worth; n = min(n, 250) if ceiling and n > 255 else n & 255
        return n-n*s.j.m[0x849]//10 & 255                                                    # 10% less per vehicle of difference

    # --- where to attack from -----------------------------------------------------------------------------------------------
    def neighbours(s, y, x):
        """In the game's order ($1F446): from bottom to top."""
        g = -1 if y % 2 == 0 else 0
        return [(y+1, x+g), (y+1, x+g+1), (y, x-1), (y, x+1), (y-1, x+g), (y-1, x+g+1)]
    def protection(s, k): return s.j.rom[0x2B18E+s.j.terrain(k)[0]]
    def score_targets(s, u, second, distant, speed=None):
        """Each target scores the six cells around it: worth + terrain protection; a cell keeps its best score ($1AC78)."""
        scores = bytearray(4096); speed = u.model.speed if speed is None else speed
        for i in range(8):
            c = s.j.side(i)
            if not s.enemy(c): continue
            for v in s.j.army(c):
                if not v.in_play or v.aboard or v.flags & 128: continue
                if not distant and speed and speed < distance(u.x, u.y, v.x & 63, v.y & 63): continue
                if not s.best_attack(u, v)[1]: continue
                n = s.value_of(u, v, second, ceiling=True)
                if n is None: continue
                for y, x in s.neighbours(v.y, v.x):
                    if 0 <= y < 64 and 0 <= x < 64: k = y*64+x; scores[k] = max(scores[k], min(255, n+s.protection(k)))
        for v in s.j.units():                                                               # an occupied cell is of no use
            if v.in_play and not v.flags & 128 and (v.y, v.x) != (u.y, u.x): scores[v.cell] = 0
        return bytearray(n if n >= 8 else 0 for n in scores)
    def best_cell(s, scores, flagmap, role):
        """The permitted cell with the best score. Among equals, the game advances by a number drawn from 0 to 15, without going back to the start ($1F36C):
        if there are few, it is almost always the last one, the southernmost."""
        skip = s.randomness()[0] >> 12; permitted = {DO_ATTACK: 4, BOARD: 2}.get(role, 1); options, better = None, 0
        for k in range(4096):
            if not flagmap[k] & permitted or scores[k] < better or not scores[k]: continue
            if scores[k] == better:
                if not skip: continue
                skip -= 1
            options, better = k, scores[k]
        return options
    def choose_neighbour(s, u, k, second):
        """From cell k, which enemy to attack? The most interesting; among equals, it rotates by a number drawn from 1 to 16 ($1FB18)."""
        scores = []
        for y, x in s.neighbours(k >> 6, k & 63):
            v = s.unit_at(y, x); n = None
            if v and v.side != s.side.i and not s.j.side(v.side).allies & s.side.allies: n = s.value_of(u, v, second, ceiling=False)
            if n is not None: scores.append((n, v))
        turn = (s.randomness()[1] & 15)+1; equals = [v for n, v in scores if n == max(q for q, _ in scores)]
        return equals[(turn-1) % len(equals)] if equals else None
    def unit_at(s, y, x):
        if not (0 <= y < 64 and 0 <= x < 64): return None
        return next((v for i in range(8) if s.j.side(i).team for v in s.j.army(s.j.side(i)) if v.in_play and not v.aboard and (v.y & 63, v.x) == (y, x)), None)

    # --- 攻撃, the attack pass ($1ABE6) ------------------------------------------------------------------------------------------
    def dares(s, u):
        """A loaded transport, infantry or engineers almost never attack: 17 chances in 256."""
        return not (u.carrying or u.model.capture or u.model.engineers) or s.randomness()[0] < 0x1100
    def attack(s, u, cost, flagmap, second, distant=False):
        """Returns (cell to attack from, target). Cell None: it gives up. Target None: it advances to that cell without attacking this turn."""
        k = s.best_cell(s.score_targets(u, second, distant), flagmap, DO_ATTACK); fixed_gun = u.model.kind in (TANK_DESTROYER, ANTITANK)
        if fixed_gun and not distant:                                                            # does not go out without a target already in contact
            k = u.cell
            if not s.choose_neighbour(u, k, second): k = None
        if k is None: return None, None
        v = s.choose_neighbour(u, k, second)
        return k, None if distant or fixed_gun and k != u.cell else v


def contact_threat(j, a, v):
    """Can a hurt v at close range? Its four weapons count ($DD7E)."""
    ai = Computer(j)
    if not ai.weather_allows(a, v): return False
    c = v.model.target_class
    return any(w.reach < 2 and a.ammo(k) and not (0x1A <= w.type < 0x1D and j.ground == 5) and (w.rounds if c else j.rom[0x30D96+14*w.i+7] >> 4)*w.effectiveness[c] & 255 for k, w in enumerate(a.model.weapons))


# --- 占領, taking towns ---------------------------------------------------------------------------------------------------
PORT_, AIRFIELD_, TOWN_, CAPITAL_ = 1, 2, 3, 4                                # kinds of building in table $22C8C
ON_FOOT = 17                                                                     # infantry movement mode


class Conqueror(Computer):
    def __init__(s, state):
        super().__init__(state); s.target = s.target_capital()
    def building(s, k):
        """(side, kind) of the building on this cell, or None."""
        n = s.j.rom[0x22C8C+s.j.terrain(k)[0]]; return None if n == 255 else (n >> 4, n & 15)
    def takeable(s, k):
        b = s.building(k); return bool(b and b[0] != s.side.i and not (b[0] < 8 and s.j.side(b[0]).allies & s.side.allies))
    def far_from_target(s, y, x): return not (s.target and distance(x, y, s.target.x & 63, s.target.y & 63) < 6)
    def foot_soldier_near(s, k, excluding=None):
        """One of its infantry units, on foot, less than 6 steps from this cell?"""
        cost, _ = reach(s.j, k >> 6, k & 63, ON_FOOT, 6); return any(v.in_play and v.n != excluding and not v.aboard and v.model.capture and cost[v.cell] != 255 for v in s.j.army(s.side))
    def already_targeted(s, u, k, distant):
        """$1A23A: no point going if another foot soldier is already near, except around the target capital."""
        return s.far_from_target(k >> 6, k & 63) and (u.carrying or distant) and s.foot_soldier_near(k, u.n)
    def score_towns(s, u, distant):
        """200 − distance (in steps of 4) − a quarter of the distance to its own capital. One unit in two counts the latter backwards:
        half the foot soldiers take the towns near home, the other half pushes outwards ($1A080)."""
        scores = bytearray(4096)
        for k in range(4096):
            if not s.takeable(k): continue
            y, x = k >> 6, k & 63; d = distance(x, y, u.x & 63, u.y & 63); bonus = 1
            if not s.building(k)[1]: bonus = 3
            elif (u.carrying or d >= u.model.speed) and s.already_targeted(u, k, distant): continue
            at_own_place = distance(x, y, s.side.x & 63, s.side.y & 63)
            if u.n-s.side.first_slot & 1: at_own_place = 95-at_own_place & 255
            scores[k] = 200-((at_own_place >> 2)+(d & 0xFC))+bonus & 255
        if u.model.capture:
            if scores[u.cell]: scores[u.cell] = 255                                      # finishing the town already started comes before everything
        elif u.carrying:                                                               # a transport aims for the surroundings, where one can get off
            for k in range(4096):
                if scores[k] and s.takeable(k):
                    for q in around(k >> 6, k & 63)[1:]:
                        if q is not None: scores[q] = scores[k]
            t = s.j.rom[0x1BC06+4*u.model.transport_class:0x1BC0A+4*u.model.transport_class]; t = int.from_bytes(t, 'big')
            for k in range(4096):
                if not s.j.rom[t+s.j.terrain(k)[0]]: scores[k] = 0
        for v in s.j.units():
            if v.in_play and not v.flags & 128 and (v.y, v.x) != (u.y, u.x): scores[v.cell] = 0
        return scores
    def infantry_transport(s, u):
        """Only transports that carry nothing but infantry make this pass ($19FC8)."""
        f = 0x2B1F2+34*u.model.i; return u.carrying and not (s.j.rom[f+16] << 8 | s.j.rom[f+17]) & 0xFF8 and any(p.model.capture for _, p in u.hold)
    def capture(s, u, flagmap, distant): return s.best_cell(s.score_towns(u, distant), flagmap, 1)

    # --- drop its infantry? ($1A414) ----------------------------------------------------------------------------------------
    def has_glider(s, u):
        """$1AAE0. Takes any equipment without effect for a glider: a tank or supplies as well."""
        return any(u.ammo(k) and a.ammo[u.loadout] and not any(a.effectiveness) and not a.precision and (a.type == GLIDER or not s.j.fixes('false_glider')) for k, a in enumerate(u.model.weapons[:3]))
    def unload(s, u, k):
        """The transport is at k. Returns (passenger, cell) or None."""
        p = next((p for _, p in u.hold if p.model.capture), None)
        if not u.carrying or not p: return None
        t = 0x1BCE6 if s.has_glider(u) else int.from_bytes(s.j.rom[0x1BC06+4*u.model.transport_class:0x1BC0A+4*u.model.transport_class], 'big')
        if not s.j.rom[t+s.j.terrain(k)[0]]: return None
        momentum = (s.randomness()[1] & 3)+1
        # out of fuel, or target capital less than 6 cells away: get off without discussion
        presse = u.fuel < 7 or not s.far_from_target(u.y & 63, u.x & 63)
        if not presse:
            cost, _ = reach(s.j, k >> 6, k & 63, ON_FOOT, momentum, u)
            if not any(cost[q] != 255 and s.takeable(q) for q in range(4096)): return None
            if s.far_from_target(k >> 6, k & 63) and s.foot_soldier_near(k): return None
        _, flagmap = reach(s.j, k >> 6, k & 63, ON_FOOT, 2, u); options = []
        for y, x in s.neighbours(k >> 6, k & 63):
            if not (0 <= y < 64 and 0 <= x < 64) or not flagmap[y*64+x] & 1 or not s.j.rom[0x22CF0+s.j.terrain(y*64+x)[0]]: continue
            if presse or any(s.takeable(q) and distance(x, y, q & 63, q >> 6) <= 2*p.model.speed for q in range(4096)): options.append(y*64+x)
        n = (s.randomness()[1] & 15)+6; return (p, options[(n-1) % len(options)]) if options else None


    # --- 射撃, long-range fire ($1B5BC) -----------------------------------------------------------------------------------------
    def weapon_in_range(s, u, v):
        """The first weapon of range 2 or more that reaches v and can harm it ($1B7A4). Foul weather does not stop planes, contrary to the rule."""
        t = s.j.weather_now; a, b = u.model, v.model
        if t and (37 <= a.kind <= 41 and t in (STORM, BLIZZARD) or a.airborne != b.airborne): return None
        d = distance(u.x, u.y, v.x & 63, v.y & 63); return next((k for k, w in enumerate(a.weapons[:3]) if w.reach >= 2 and w.reach >= d and w.effectiveness[b.target_class & 7] and u.ammo(k)), None) if d >= 2 else None
    def shot(s, u):
        """8 per vehicle of a loaded transport, 6 per infantry, 2 otherwise, plus a random 0 to 63: it mostly fires by guesswork. Returns (target, weapon slot).
        Game bug: the slot is that of the last enemy examined, not of the target chosen."""
        place, options, better = None, None, 0
        for i in range(8):
            c = s.j.side(i)
            if i == s.side.i or not s.enemy(c): continue
            for v in s.j.army(c):
                if not v.in_play or v.aboard or v.flags & 128 or (k := s.weapon_in_range(u, v)) is None: continue
                place = k; n = (8 if v.carrying else 6 if v.model.capture else 2)*v.strength+(s.randomness()[1] & 63) & 255
                if n > better or n == better and n and v.cell < options.cell: options, better, good = v, n, k
        return (options, good if s.j.fixes('weapon') else place) if options else None

    # --- 補充, recovering in the rear ($1E53E) -------------------------------------------------------------------------------------
    WITHDRAW = 17                                                                        # role kept from one turn to the next
    def table(s, a, tier): return int.from_bytes(s.j.rom[a+4*tier:a+4*tier+4], 'big')
    def must_withdraw(s, u, distant):
        """Under 4 vehicles, at random, the more willingly the more experienced it is. A damaged unit of 4 or more only thinks of it in distant passes, one time in four."""
        if s.j.m[u.a+22] == s.WITHDRAW: return True
        if u.carrying or u.strength >= u.model.strength: return False
        if u.strength < 4: a = 0x1E7C0+10*u.strength+2*(u.experience//50); return (s.j.rom[a] << 8 | s.j.rom[a+1]) >= (s.randomness()[1] & 255)
        return bool(distant) and (s.randomness()[1] & 255) < 64
    def refuges(s, u):
        """Its buildings of the right kind, reachable some day; the nearest as the crow flies is worth the most ($1E650)."""
        scores = bytearray(4096); t = s.table(0x1BE12, u.model.transport_class); cost, _ = reach(s.j, u.y, u.x, u.model.movement, 250, u)
        for k in range(4096):
            if (b := s.building(k)) and b[0] == s.side.i and s.j.rom[t+s.j.terrain(k)[0]] and cost[k] not in (255, 250): scores[k] = 250-distance(u.x, u.y, k & 63, k >> 6)
        for v in s.j.units():
            if v.in_play and not v.flags & 128 and (v.y, v.x) != (u.y, u.x): scores[v.cell] = 0
        return scores

    # --- 補給, going to refuel ($1B898) -------------------------------------------------------------------------------------------------
    def short_of(s, u):
        """'fuel': two turns of road or less. 'ammo': less than a third for its first three weapons."""
        m = u.model
        if not m.speed: return None
        if 2*m.speed & 255 >= u.fuel: return 'fuel'
        if m.kind == 40: return None
        return 'ammo' if (sum(u.ammo(k) for k in range(3)) & 255) < (sum(a.ammo[u.loadout] for a in m.weapons[:3])+2)//3 else None
    def supply_points(s, u, need):
        """Its bases, the surroundings of a suitable supplier, an aircraft carrier in reach; always the nearest."""
        m = u.model; scores = bytearray(4096); bases = s.table(0x1BE12, m.transport_class); ground = s.table(0x1BC06, m.transport_class)
        for k in range(4096):
            if (b := s.building(k)) and b[0] == s.side.i and s.j.rom[bases+s.j.terrain(k)[0]]: scores[k] = 8
        if not (need == 'ammo' and m.fuel_only):                                         # this one only gets fuel from a truck
            for v in s.j.army(s.side):
                f = 0x2B1F2+34*v.model.i; r = v.model.supplies & m.supplier
                if v.in_play and r and (r & 2 or v.ammo(0)) and not (s.j.rom[f+16] << 8 | s.j.rom[f+17]):
                    for q in around(v.y, v.x)[1:]:
                        if q is not None: scores[q] = scores[q]+1 & 255
            for k in range(4095):
                if not s.j.rom[ground+s.j.terrain(k)[0]]: scores[k] = 0
        for v in s.j.units():
            if v.in_play and not v.flags & 128 and (v.y, v.x) != (u.y, u.x): scores[v.cell] = 0
        if m.airborne:
            _, flagmap = reach(s.j, u.y, u.x, m.movement, m.speed, u)
            for k in range(4096):
                if flagmap[k] & BOARDED: scores[k] = 10
        return bytearray(250-distance(u.x, u.y, k & 63, k >> 6) if n else 0 for k, n in enumerate(scores))
    def resupply(s, u, need, flagmap):
        """Here, boarding counts as stopping."""
        return s.best_cell(s.supply_points(u, need), bytes(q & ~2 | 1 if q & 2 else q for q in flagmap), 3)


# --- 購入, buying ($207EE) --------------------------------------------------------------------------------------------------
class Buyer(Conqueror):
    """Thirty-two wishes, taken in order. For each: is it needed? a slot in the army? a vacant cell? enough to pay? then the cell is drawn."""
    def __init__(s, state, catalogue=None, without_land=False):
        super().__init__(state); s.models = catalogue or s.catalogue(); s.without_land = without_land; s.some_places = False; s.slots = s.side.slots; s.purchases = []

    def catalogue(s):
        """For each kind, its nation's most advanced model: available, allowed by the scenario ($989A). Returns 4 ranks per kind."""
        r, m = s.j.rom, s.j.m; A = [0xFFFF]*256; room = 0xA2F4+44*s.side.nation; w = lambda a: r[a] << 8 | r[a+1]
        for i in range(690):
            e, t = 0x280EC+12*i, r[0x2B1F2+34*i+22]; rank = r[e]
            if m[0xCA00+(i >> 2)] >> 2*(i & 3) & 3 != 1 or rank > 127: continue
            if not int.from_bytes(r[0x99AA+4*r[e+6]:0x99AE+4*r[e+6]], 'big') >> s.side.nation & 1 or not m[0xCC09+(t >> 3)] >> (t & 7) & 1: continue
            if A[4*t] < 0x8000:
                rank = rank-r[0x280EC+12*A[4*t]] & 255
                if rank > 127: continue
            n = r[room+t]
            if not n: continue
            while rank >= n: A[4*t:4*t+n] = A[4*t+1:4*t+n]+[0xFFFF]; rank -= 1
            if A[4*t+rank] > 0x7FFF or w(e+4) >= w(0x280EC+12*A[4*t+rank]+4): A[4*t+rank] = i
        return A
    def model(s, kind): return s.models[4*kind] if s.models[4*kind] != 0xFFFF else None

    # --- what it counts ---------------------------------------------------------------------------------------------------
    def alive(s, c=None): return [v for v in s.j.army(c or s.side) if v.in_play]
    def n(s, *kinds): return sum(v.model.kind in kinds for v in s.alive())
    def opponents(s):
        """If there is a player among its enemies, it looks only at them ($227F0)."""
        e = [c for i in range(8) if i != s.side.i and s.enemy(c := s.j.side(i))]; h = [c for c in e if c.team == 1]
        return [c for c in e if c.team != 2] if h else e
    def enemies(s, *kinds): return sum(v.model.kind in kinds for c in s.opponents() for v in s.alive(c))
    def close_ones(s, radius, tier): return sum(distance(s.side.x, s.side.y, v.x & 63, v.y & 63) <= radius and v.model.target_class & 7 == tier for c in s.opponents() for v in s.alive(c))
    def measure_budget(s):
        """0: comfortable (8,000), 1: average (3,000); below that, one time in two 2: no planes this turn ($22B36)."""
        return 0 if s.side.funds >= 8000 else 1 if s.side.funds >= 3000 else 1+(s.randomness()[1] & 1)
    def measure_alert(s):
        """The nearest visible enemy, in movement points of a tank (in cells for a plane): 2 under 6, 1 under 18 ($22A3C)."""
        cost, _ = reach(s.j, s.side.y, s.side.x, 5, 18); a = 0
        for i in range(8):
            if i == s.side.i or not s.enemy(s.j.side(i)): continue
            for v in s.alive(s.j.side(i)):
                if v.flags & 128: continue
                d = distance(s.side.x, s.side.y, v.x & 63, v.y & 63) if v.model.airborne else cost[v.cell]
                if d < 6: return 2
                if d < 18: a = 1
        return a
    def works_to_do(s):
        """Its buildings under 250 durability (an airfield less than 6 cells from the capital is forgotten), and structures to rebuild ($220F2)."""
        t = 0
        for k in range(4096):
            q = s.j.rom[0x1C3AA+s.j.terrain(k)[0]]
            if q == 7: t += 1
            elif q == 0 and (b := s.building(k)) and b[0] == s.side.i and (b[1] in (TOWN_, CAPITAL_) or b[1] == AIRFIELD_ and distance(s.side.x, s.side.y, k & 63, k >> 6) >= 6): t += s.j.durability(k) < 250
        return t & 255
    def outside_fort(s, kind): return sum(v.model.kind == kind and s.j.terrain(v.cell)[0] not in (0x40, 0x41) for v in s.alive())

    # --- is it needed? (one method per wish; P: maximum size of the army) -----------------------------------------------------
    def wants_engineers(s):
        if s.alert == 2 or s.model(28) is None: return False
        t = s.works_to_do(); return t > 0 and s.n(28) < min(t, s.slots//12+1, 4)
    def wants_supplier(s):
        """One per six ground units, four at most. Flaw: when that count is an exact multiple of six, it buys none."""
        ground = sum(not s.j.rom[0x2B1F2+34*v.model.i+25] & 0xE6 for v in s.alive()); return s.model(27) is not None and s.n(27) < ground//6 and (ground % 6 != 0 or s.j.fixes('six')) and s.n(27) < 4
    def wants_infantry(s): return all(s.model(g) is None for g in range(13, 21)) or s.model(36) is not None and sum(v.model.capture for v in s.alive()) < 4
    def wants_transport(s):
        """One per two possible passengers: infantry, and towed artillery that is not in a fort."""
        if s.alert == 2 or s.model(26) is None: return False
        w = sum(v.model.capture for v in s.alive())+s.outside_fort(30)+s.outside_fort(31)+s.outside_fort(32)
        t = sum(bool(s.j.rom[0x2B1F2+34*v.model.i+17] & 7) and not s.j.rom[0x2B1F2+34*v.model.i+25] & 0x22 for v in s.alive()); return bool(w) and t < w and t < (w+3)//2
    def wants_landing(s): return s.without_land and s.model(39) is not None and s.n(39) < s.slots//10
    def wants_transport_plane(s):
        """Target capital out of reach by land. Flaw: the count of airfields around the target reads the raw terrain, not the kind of building."""
        if s.model(10) is None or s.n(10) >= 2: return False
        cost, _ = reach(s.j, s.side.y, s.side.x, 5, 250); c = s.target
        if not c or cost[(c.y & 63)*64+(c.x & 63)] != 255: return False
        _, flagmap = reach(s.j, c.y & 63, c.x & 63, 5, 20); return s.n(10) < (sum(bool(flagmap[k]) and (bool((b := s.building(k)) and b[1] == AIRFIELD_) if s.j.fixes('airfields') else s.j.terrain(k)[0] & 15 == 2) for k in range(4096)) & 255)
    def wants_interceptor(s): return s.model(2) is not None and s.budget != 2 and s.close_ones(15, 0) >= 4 and s.n(2) < 3
    def wants_fighter(s):
        if s.model(0) is None or s.budget == 2: return False
        a = s.n(0, 3); return not a or a < s.slots//2 and a < s.enemies(*range(12))
    def a_tenth(kind): return lambda s: s.model(kind) is not None and s.budget != 2 and s.n(kind) < s.slots//10
    wants_dive_bomber, wants_fighter_bomber, wants_attack_plane = a_tenth(6), a_tenth(1), a_tenth(4)
    def wants_torpedo_bomber(s):
        if s.model(7) is None or s.budget == 2: return False
        e = s.enemies(37, 38, 39); a = s.n(7, 8); return e > 0 and (not a or a < e)
    def antitank(kind): return lambda s: s.model(kind) is not None and s.close_ones(6, 1) > 0 and s.n(18, 29) < (s.randomness()[1] & 1)+2
    wants_tank_destroyer, wants_towed_antitank = antitank(18), antitank(29)
    def wants_flak(s):
        e = s.enemies(0, 1, 2, 3, 4, 5, 6, 9, 10, 11); a = s.n(24, 25, 32); return e > 0 and a < e and a < s.slots//6
    def wants_self_propelled_antitank(s): return s.model(19) is not None and s.enemies(15) > 0 and s.n(19) < s.slots//16
    def half_tanks(kind): return lambda s: s.model(kind) is not None and s.n(15, 16, 17) < (s.randomness()[1] & 3)+s.slots//2
    wants_cruiser, wants_infantry_tank = half_tanks(16), half_tanks(17)
    def wants_tank(s):
        g = 15 if s.model(15) is not None else 14; return s.model(g) is not None and s.n(g) < (s.randomness()[1] & 3)+s.slots//2
    def wants_artillery(s): return s.n(21, 22, 23, 30, 31) < s.slots//5
    def wants_flamethrower(s): return s.model(20) is not None and not s.n(20)
    def scout(kind): return lambda s: s.model(kind) is not None and s.n(13, 14) < 3
    wants_armoured, wants_light_tank = scout(13), scout(14)
    def wants_ship(s):
        """Against the target side's submarines, as many small ships; otherwise as many as its surface ships, an eighth of the army at most."""
        if s.model(37) is None or not s.target: return False
        them = [v.model.kind for v in s.alive(s.target)]
        if them.count(41): return sum(v.model.kind == 37 and v.model.strength < 6 for v in s.alive()) < them.count(41)
        return s.n(37) < sum(37 <= g < 41 for g in them) and s.n(37) < s.slots//8
    def wants_submarine(s):
        e = s.enemies(38, 39); a = s.n(41); return s.model(41) is not None and e > 0 and a < s.slots//16 and (a < e//2 if e//2 else not a)
    def wants_supply_ship(s): return s.model(40) is not None and not s.n(40) and any(v.model.supplier & 2 and v.model.speed*4 & 255 >= v.fuel for v in s.alive())
    def wants_aircraft_carrier(s):
        if s.model(38) is None or s.n(38) >= 2 or s.side.funds < 20000: return False
        a = [b for k in range(4096) if distance(s.side.x, s.side.y, k & 63, k >> 6) < 6 and (b := s.building(k)) and b[1] == AIRFIELD_]; return 0 < sum(b[0] == s.side.i for b in a) < 3
    def wants_train(s):
        """Flaw: the first two searches read their movement mode at addresses 5 and 11 of the cartridge instead of the values 5 and 11.
        They find 0 there, the mode of planes: a train is therefore only wanted if the target is more than 20 cells away as the crow flies."""
        if s.model(34) is None or not s.target: return False
        c = s.target.y & 63, s.target.x & 63; cost, _ = reach(s.j, s.side.y, s.side.x, 5 if s.j.fixes('trains') else s.j.rom[5], 20)
        if cost[c[0]*64+c[1]] != 255: return False
        la, _ = reach(s.j, *c, 11 if s.j.fixes('trains') else s.j.rom[11], 10); here, _ = reach(s.j, s.side.y, s.side.x, s.j.model(s.model(34)).movement, 250)
        return any(a != 255 and b != 255 for a, b in zip(la, here)) and s.n(34) < 2
    def wants_bomber(s): return s.model(11) is not None and s.side.funds >= 10000 and s.n(11) < s.slots//(6 if s.without_land else 10)
    def wants_helicopter(s): return s.model(9) is not None and s.budget != 2 and s.n(9) < 2

    # --- where to put it? ---------------------------------------------------------------------------------------------------------
    def vacant_ones(s):
        l = {v.cell for v in s.j.units() if v.in_play}; return [k for k in range(4096) if k not in l and distance(s.side.x, s.side.y, k & 63, k >> 6) < 6]
    def places_list(s, what):
        """{cell: 1, or 4 for a capital, taken straight away}."""
        r = {}
        if what in ('ground', 'station'):
            for k in s.vacant_ones():
                b = s.building(k)
                if distance(s.side.x, s.side.y, k & 63, k >> 6) < 2:
                    if (t := s.j.terrain(k)[0]) and s.j.rom[0x22C28+t]: r[k] = 4 if b and b[1] == CAPITAL_ else 1
                elif b == (s.side.i, TOWN_): r[k] = 1
            s.some_places = bool(r)
            if what == 'station': m = s.model(34); m = s.j.model(m if m is not None else 0xFFFF).movement; r = {k: v for k, v in r.items() if 10 in reach(s.j, k >> 6, k & 63, m, 10)[0]}
        elif what == 'offshore':                                                              # a port that leads to the open sea
            cost, _ = reach(s.j, s.side.y, s.side.x, 11, 16); r = {k: 1 for k in s.vacant_ones() if s.building(k) == (s.side.i, PORT_) and cost[k] < 14}
            s.some_places = s.some_places or bool(r)                                              # the game forgets to clear this flag
        else: r = {k: 1 for k in s.vacant_ones() if s.building(k) == (s.side.i, dict(air=AIRFIELD_, port=PORT_)[what])}; s.some_places = bool(r)
        return r
    def draw_cell(s, places_list):
        """A draw from 0 to 31 moves down the list; a capital met on the way is taken straight away ($22684)."""
        n = s.randomness()[1] & 31
        while places_list:
            for k in sorted(places_list):
                if places_list[k] == 4 or not n: return k
                n -= 1
        return None
    def payable(s, kind):
        m = s.model(kind); return m is not None and s.side.funds >= s.j.model(m).strength*s.j.model(m).vehicle_price

    # --- what to take, when there is a choice? ----------------------------------------------------------------------------------------
    def either(s, a, b):
        """Heads or tails between two kinds, if money allows both."""
        if s.payable(a): return b if s.payable(b) and not s.randomness()[1] & 1 else a
        return b if s.payable(b) else None
    def boarded(s, land, sea):
        """With an aircraft carrier, one time in four the carrier-borne version."""
        g = sea if s.n(38) and not s.randomness()[1] & 3 else land; return g if s.payable(g) else None
    def alone(kind): return lambda s: kind if s.payable(kind) else None
    def self_propelled_artillery(s): return s.either(22, 23) if s.side.funds >= 2000 else None
    def towed_artillery(s): return s.either(30, 31) if s.side.funds >= 1000 else 21 if s.payable(21) else None
    # wish: (is it needed?, where, what, buy another? from a draw; None: never, and without a draw)
    QUART, HALF = (lambda h: not h & 3), (lambda h: not h & 1)
    WISHES = dict(
        engineers=(wants_engineers, 'ground', alone(28), QUART), supplier=(wants_supplier, 'ground', alone(27), None), infantry=(wants_infantry, 'ground', alone(36), lambda h: h & 1), transport=(wants_transport, 'ground', alone(26), 'always'),
        landing=(wants_landing, 'offshore', alone(39), None), transport_plane=(wants_transport_plane, 'air', alone(10), QUART), interceptor=(wants_interceptor, 'air', alone(2), QUART), fighter=(wants_fighter, 'air', lambda s: s.boarded(0, 3), QUART),
        dive_bomber=(wants_dive_bomber, 'air', alone(6), QUART), fighter_bomber=(wants_fighter_bomber, 'air', alone(1), QUART), attack_plane=(wants_attack_plane, 'air', alone(4), QUART), torpedo_bomber=(wants_torpedo_bomber, 'air', lambda s: s.boarded(7, 8), QUART),
        tank_destroyer=(wants_tank_destroyer, 'ground', alone(18), QUART), towed_antitank=(wants_towed_antitank, 'ground', alone(29), QUART), antiaircraft_tank=(wants_flak, 'ground', alone(24), HALF),
        flak=(wants_flak, 'ground', lambda s: 25 if s.payable(25) else 32 if s.payable(32) else None, HALF), self_propelled_antitank=(wants_self_propelled_antitank, 'ground', alone(19), QUART), cruiser=(wants_cruiser, 'ground', alone(16), QUART), infantry_tank=(wants_infantry_tank, 'ground', alone(17), QUART),
        tank=(wants_tank, 'ground', lambda s: (g := 15 if s.model(15) is not None else 14) if s.payable(15 if s.model(15) is not None else 14) else None, QUART), self_propelled_artillery=(wants_artillery, 'ground', self_propelled_artillery, HALF), artillery=(wants_artillery, 'ground', towed_artillery, HALF),
        flamethrower=(wants_flamethrower, 'ground', alone(20), QUART), armoured=(wants_armoured, 'ground', alone(13), QUART), light_tank=(wants_light_tank, 'ground', alone(14), QUART), ship=(wants_ship, 'port', alone(37), QUART), submarine=(wants_submarine, 'port', alone(41), QUART),
        supply_ship=(wants_supply_ship, 'port', alone(40), QUART), aircraft_carrier=(wants_aircraft_carrier, 'port', alone(38), QUART), train=(wants_train, 'station', alone(34), QUART), bomber=(wants_bomber, 'air', alone(11), QUART), helicopter=(wants_helicopter, 'air', alone(9), QUART))
    CALM = list(WISHES)
    ALERT = 'tank_destroyer towed_antitank antiaircraft_tank cruiser infantry_tank tank infantry flak self_propelled_antitank interceptor fighter dive_bomber fighter_bomber attack_plane torpedo_bomber self_propelled_artillery artillery flamethrower armoured light_tank supplier ship submarine supply_ship aircraft_carrier train bomber helicopter'.split()
    def buy(s):
        s.budget = s.measure_budget(); s.alert = s.measure_alert()
        for e in s.ALERT if s.alert == 2 else s.CALM:
            wants, where, what, again = s.WISHES[e]
            while wants(s):
                place = next((v for v in s.j.army(s.side) if not v.in_play), None)
                if not place: break
                places_list = s.places_list(where)
                if not s.some_places or (g := what(s)) is None or (k := s.draw_cell(places_list)) is None: break
                s.produce(place, s.model(g), k)
                if again != 'always' and (again is None or not again(s.randomness()[1])): break
        return s.purchases
    def produce(s, v, i, k):
        """A brand new, complete unit, which will only act next turn ($FC96)."""
        m = s.j.model(i); s.side.funds -= m.strength*m.vehicle_price; a = s.j.m
        a[v.a+20:v.a+24] = bytes(4); v.y, v.x = k >> 6, k & 63; a[v.a+2], a[v.a+3] = i >> 8, i & 255; v.status = 128 | m.strength; v.fuel = m.fuel; v.experience = 0
        for q in range(4): a[v.a+10+q] = 255; v.set_ammo(q, m.weapons[q].ammo[0])
        v.side = s.side.i; v.flags &= 0x8F; s.purchases.append((i, k))


from pathing import *
