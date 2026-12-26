"""A whole game between computers, rules and decisions rewritten. tests/test_game.py plays it alongside the cartridge and compares everything.

    p = Game(rom, ram)              ram: the game's 64 KB at the start of a side's turn ($8652)
    while p.play_side(): pass       false once the game is over"""
from passes import *
from day import *
from bugs import *
import combat


class Game(State):
    """The rules, plus what a game keeps in hand: the sight of the active side and the unit taken."""
    SIGHTS = 0x4000
    def __init__(s, rom, ram, corrections=()): super().__init__(rom, ram); s.corrections = corrections
    def take(s, u, copied=False):
        """$FFCD0C, and the copy of the unit before its action at $FFD000."""
        s.m[0xCD0C:0xCD10] = (0xFFFF0000 | u.a).to_bytes(4, 'big')
        if copied: s.m[0xD000:0xD018] = s.m[u.a:u.a+24]
    # --- sight ($12776, $1280A, $126E4) -------------------------------------------------------------------------------------
    def reveal(s, x, y, r):
        for Y in range(max(0, y-r), min(64, y+r+1)):
            for X in range(max(0, x-r-1), min(64, x+r+2)):
                if s.on_map_area(X, Y) and distance(x, y, X, Y) <= r: s.m[s.SIGHTS+Y*8+(X >> 3)] |= 1 << (X & 7)
    def look(s):
        s.m[s.SIGHTS:s.SIGHTS+512] = bytes(512)
        for k in s.seen_cells(): s.m[s.SIGHTS+(k >> 3)] |= 1 << (k & 7)
    def refresh(s):
        b = s.fog()
        for u in s.units():
            if u.in_play: u.flags = u.flags & 127 | (128 if b and not s.m[s.SIGHTS+(u.cell >> 3)] >> (u.x & 7) & 1 else 0)
    def finish(s, u, fuel_before=None):
        """$C6B0. The fuel before the action is that of the copy."""
        super().finish(u, s.m[0xD005])
        if u.in_play: s.reveal(u.x, u.y & 63, s.sight_range(u))
        s.refresh()
    def eliminate(s, c, winner):
        """Without a human player, the first elimination ends the game; otherwise when only allies remain."""
        super().eliminate(c, winner); s.finished = s.finished or not any(s.side(i).team == 1 for i in range(8)) or s.all_allied()
        if s.finished: raise Finished
    finished = False
    def automatic_refuels(s):
        for u in s.army(s.active):
            s.take(u)
            if u.in_play and not u.acted and not u.supplied:
                s.take(u, True)
                if (where := s.base(u)):
                    before = bytes(s.m[u.a:u.a+24])
                    if s.resupply_unit(u, where) and s.m[u.a:u.a+24] != before: u.supplied = True
    # --- moving ($AB34) --------------------------------------------------------------------------------------------------------
    def way(s, k, cost, flagmap, entry):
        """From k to the departure, going back up the costs ($AD92). The game writes it at $FFCE00 over the previous one, whose end stays readable."""
        l = [k]
        while cost[l[-1]]:
            c = l[-1]; left_over = cost[c]-entry[c] & 255; a = 0xAE10+(0 if c & 1 else 12)+(0 if c >> 6 & 1 else 24)
            for q in range(6):
                n = c+int.from_bytes(s.rom[a+2*q:a+2*q+2], 'big', signed=True)
                if 0 <= n < 4096 and not flagmap[n] & 8 and cost[n] == left_over: l.append(n); break
            else: break
        for i, c in enumerate(l): s.m[0xCE00+2*i], s.m[0xCE01+2*i] = c & 63, c >> 6
        return l
    def travel(s, u, way, cost, flagmap):
        """Follows the path (from arrival to departure). A hidden enemy stops it, on the last cell where one can end. True if the goal is reached."""
        r = way[::-1]; n = next((i for i, k in enumerate(r) if flagmap[k] & TRAP), len(r)-1); setback = False
        while n and not flagmap[r[n]] & 3: n -= 1; setback = True
        k = r[n]
        if u.carrying: u.gain(cost[k])
        u.fuel = max(0, u.fuel-cost[k])
        if not s.m[0xCDD2]:                                                                  # shown turn: sight extends at each step; hidden: on arrival only
            for q in r[1:n+1]: s.reveal(q & 63, q >> 6, s.sight_range(u))
        u.y, u.x = k >> 6, k & 63
        if flagmap[k] & TRAP: combat.ambush(s, u); return False
        return not setback
    # --- the turn -----------------------------------------------------------------------------------------------------------------
    def play_side(s):
        try:
            s.m[0xCC24] = 0
            if s.active.team == 2: Turn(s).play()
            s.start_of_turn(); return s.next_side()
        except Finished: s.finished = True; return False
    def next_side(s):
        i = s.active_side
        while True:
            i += 1
            if i == 8:
                if not next_day(s): s.finished = True; return False
                i = 0
            if s.side(i).team: break
        s.m[0xCC17] = i; s.m[0xCC10:0xCC14] = (0xFFFF0000 | s.active.a).to_bytes(4, 'big'); s.look(); s.refresh(); level = s.m[0xCC27]
        s.m[0xCDD2] = int(not s.m[0xCDE6] and s.active.team == 2 and level not in (0, 3)); write_catalogue(s, catalogue(s, s.active)); research(s, s.active); return True
class Finished(Exception): pass


class Goal:
    """The target capital, remembered at the start of the turn."""
    def __init__(s, c): s.i, s.y, s.x, s.first_slot, s.slots = c.i, c.y, c.x, c.first_slot, c.slots


class Turn(Strategy):
    """The computer's turn ($19E7A): some thirty passes over the whole army, then the purchases."""
    def __init__(s, p):
        super().__init__(p, read_catalogue(p), second=p.m[0x85C]); s.alert = p.m[0x85A]; s.some_places = bool(p.m[0x8E2]); s.decided_unit = None
    def take(s, u): s.j.take(u, True)
    def choose(s, u, role, scores, distant, vacant=False):
        n = int.from_bytes(s.j.rom[0x20776+2*(s.j.m[0xCC16] & 7):0x20778+2*(s.j.m[0xCC16] & 7)], 'big') if distant else min(u.model.speed, u.fuel)
        s.role = role; s.cost, s.flagged = reach(s.j, u.y & 63, u.x, u.model.movement, n, None if distant and vacant else u); return s.best_cell(scores, s.flagged, role)

    def produce(s, v, i, k): s.j.take(v); super().produce(v, i, k); s.j.reveal(v.x, v.y, s.j.sight_range(v)); s.j.refresh()
    # --- the deeds ------------------------------------------------------------------------------------------------------------------
    def stay(s, u): s.j.finish(u); (s.j.automatic_refuels() if u.model.supplies else None)                        # $204D0: a truck serves its neighbours at once
    def head_for(s, k, distant, *follow_up): return None if k is None else [('walk', k)] if distant else [('go', k), *(follow_up or [('stay',)])]
    def move(s, u, k, cost=None, flagmap=None):
        """$1FA56. A plane aboard first leaves its carrier."""
        if u.aboard and u.model.airborne and (t := s.bearer(u)) and not t.acted: s.leave(t, u)
        cost, flagmap = (s.cost, s.flagged) if cost is None else (cost, flagmap); return s.j.travel(u, s.j.way(k, cost, flagmap, costs(s.j, u.model.movement)), cost, flagmap)
    def leave(s, t, u):
        q = next(q for q in range(4) if s.j.m[t.a+10+q] == u.n-s.side.first_slot); u.aboard = False; s.j.take(u); s.j.m[t.a+10+q] |= 128
        if not t.hold: t.carrying = False
    def do_attack(s, u, v):
        place, damage = s.best_attack(u, v); combat.fight(s.j, u, place if damage or not s.weather_allows(u, v) else -1, v)
    def put(s, u, p, k): s.j.unload(u, p, k & 63, k >> 6); s.j.reveal(p.x, p.y, s.j.sight_range(p))
    def drop_cell(s, u, y, x, n):
        """A neighbour accessible by land from (y, x), vacant, drawn at random ($1D080)."""
        _, flagmap = s.vacant(y, x, 11, n); l = [Y*64+X for Y, X in s.neighbours(u.y & 63, u.x) if 0 <= Y < 64 and 0 <= X < 64 and flagmap[Y*64+X] & 1 and s.j.rom[0x1BCE6+s.j.terrain(Y*64+X)[0]] and not s.unit_at(Y, X)]
        n = (s.dice() & 15)+1; return l[n % len(l)] if l else None
    def take_action(s, u, deeds):
        """Carries out the decision of a pass."""
        for a in deeds or ():
            what = a[0]
            if what == 'walk': s.walk(u, a[1]); return
            if what == 'go':
                if a[1] == u.cell and deeds[-1][0] in ('do_attack', 'attack a neighbour', 'bomb') and deeds[-1][-1] != 'always': continue
                if not s.move(u, a[1]) and deeds[-1][0] != 'attack a neighbour': s.stay(u); return      # the garrison pass does not check that it has arrived
            elif what == 'stay': s.stay(u)
            elif what == 'remove': s.j.take(u, True); s.j.remove(u); s.j.refresh()
            elif what == 'loadout': u.flags = u.flags & 0x9F | a[1] << 5; s.j.resupply_unit(u, ('ship', None))
            elif what == 'works': s.j.works(u, a[1], a[2])
            elif what == 'bomb': combat.bomb(s.j, u)
            elif what == 'wait at the bridge':
                if u.cell == a[1]: s.give_order(u, s.BRIDGE_ORDER)
            elif what == 'board': s.j.board(u); s.give_order(u, 0) if s.role == BOARD else None
            elif what == 'merge': s.j.merge(u, a[1], a[2] == 0, bool(s.j.m[0xCDD2]), s.j.m[0xD005]); s.j.refresh()
            elif what == 'do_attack': s.do_attack(u, a[1])
            elif what == 'attack a neighbour':
                v = s.choose_neighbour(u, u.cell, s.second) if u.in_play else s.randomness() and None
                if v and u.model.kind not in (TANK_DESTROYER, ANTITANK): s.do_attack(u, v)
                else: s.stay(u)
            elif what == 'drop':                                                         # three passengers at most; when there are three, the game forgets to close the transport's turn
                y, x = s.j.m[u.a+20], s.j.m[u.a+21]
                for q in range(3):
                    k = s.drop_cell(u, y, x, 60)
                    if k is None: s.stay(u); return
                    if s.j.m[u.a+10+q] < 64: s.put(u, s.j.unit(s.side.first_slot+s.j.m[u.a+10+q]), k)
                    elif q == 2: s.stay(u); return
                if s.j.fixes('three'): s.stay(u)
            elif what == 'advance': s.advance(u, a[1])
            elif what == 'by train': s.roll(u, a[1])
    # --- marching towards a distant goal ($1EF38) ---------------------------------------------------------------------------------------
    def set_goal(s, u, k): s.j.m[u.a+16], s.j.m[u.a+17] = u.flags & 0xE0 | 0x10 | k >> 8, k & 255
    def goal(s, u): return (s.j.m[u.a+16] << 8 | s.j.m[u.a+17]) & 0xFFF
    def step_written(s, i): return (s.j.m[0xCE01+2*i] & 63)*64+(s.j.m[0xCE00+2*i] & 63)
    def trace_path(s, u):
        """The path to the goal with the current costs, then what can be done this turn ($205A4)."""
        s.end = len(s.j.way(s.goal(u), s.cost, s.flagged, s.entry)); m = u.model; s.cost, s.flagged = reach(s.j, u.y & 63, u.x, m.movement, min(m.speed, u.fuel), u); s.entry = costs(s.j, m.movement)
        for i in range(256):                                                                 # the first cell in reach; if it is taken, a vacant neighbour replaces it
            k = s.here = s.step_written(i)
            if (k >> 6, k & 63) == (u.y & 63, u.x): break
            if s.cost[k] == 255: continue
            if s.flagged[k] & 1: break
            v = next((Y*64+X for Y, X in s.neighbours(k >> 6, k & 63) if 0 <= Y < 64 and 0 <= X < 64 and s.flagged[Y*64+X] & 1), None)
            if v is not None: s.here = v; s.j.m[0xCE00+2*i], s.j.m[0xCE01+2*i] = v & 63, v >> 6; break
    def step(s, u):
        """The furthest cell of the path where one can end this turn ($1F056)."""
        i = s.end; goal = s.goal(u)
        while True:
            i -= 1; k = s.step_written(i)
            if s.cost[k] == 255: break
            if k == goal:
                if s.flagged[k] & 1: u.flags &= 0xEF; return k
                break
        while True:
            i += 1; k = s.step_written(i)
            if s.flagged[k] & 1: return k
    def under_fire(s, u):
        """The cells within 3 steps of another side's gun that can fire on u from afar, and those of its own units ($20316).
        It also counts guns hidden by the fog: its only cheat, and the guns of its allies.
        Bug: the unit counter is overwritten at each foreign gun examined; the review then stops after two units in a row that are absent, or its own."""
        zone = bytearray(4096); left_over = 255; n = 0
        while left_over >= 0 and n < 256:
            v = s.j.unit(n); n += 1
            if v.in_play and not v.aboard:
                if v.side == s.side.i and not v.flags & 128: zone[v.cell] = 1
                elif v.side != s.side.i or not s.j.fixes('artillery_seen'):
                    if not s.j.fixes('review'): left_over = 2
                    if (not s.j.fixes('artillery_seen') or not v.flags & 128 and not s.side.allies >> (v.side & 7) & 1) and s.reach_of_two(v, u):
                        _, m = s.vacant(v.y, v.x, 0, 3)
                        for k in range(4096): zone[k] |= m[k] & 1
            left_over -= 1
        return zone
    def reach_of_two(s, v, u):
        t = s.j.weather_now; a, b = v.model, u.model
        if t and (37 <= a.kind <= 41 and t in (STORM, BLIZZARD) or a.airborne != b.airborne): return False
        return any(w.reach >= 2 and w.effectiveness[b.target_class & 7] and v.ammo(k) for k, w in enumerate(a.weapons[:3])) if b.target_class & 7 < 5 else False
    def shelter(s, u, really):
        """A better protected cell next to the step becomes the goal ($1F0D0). Bug: outside a detour, the new goal is written to the wrong place;
        the unit keeps the old one, and the shelter is useless."""
        k = next(k for i in range(256) if s.cost[k := s.step_written(i)] != 255); options, better = k, 0; a = around(k >> 6, k & 63)
        for i, q in enumerate((a[0], a[2], a[5], a[1], a[3], a[4], a[6])):
            if q is None or not s.flagged[q] & 1 or u.model.speed < s.cost[q]: continue
            p = s.protection(q)
            if not i: better = p
            elif p > better: options, better = q, p
        if really: s.set_goal(u, options)
        s.trace_path(u)
    def approach(s, u, k):
        """Traces the route, going around whatever fires from afar, and returns the cell where to stop this turn."""
        s.set_goal(u, k); s.entry = costs(s.j, u.model.movement); s.trace_path(u); d = s.step(u); m = u.model; zone = None
        if not m.supplies or s.role == 18: zone = s.under_fire(u)
        if zone and zone[d]:
            before = bytes(s.j.m[MAP:MAP+4096])
            for q in range(4096):
                if zone[q]: s.j.m[MAP+q] |= 128
            s.cost, s.flagged = reach(s.j, u.y & 63, u.x, m.movement, 250, u); s.entry = costs(s.j, m.movement); s.j.m[MAP:MAP+4096] = before
        else:
            s.cost, s.flagged = reach(s.j, u.y & 63, u.x, m.movement, 250, u); s.entry = costs(s.j, m.movement); s.trace_path(u); s.step(u)
        # bug: instead of the unit's record, it reads the memory of the next unit (its column) to know whether this is a plane
        detour = bool(zone and zone[d])
        if not (m.airborne if detour or s.j.fixes('neighbour') else s.j.m[u.a+25] & 2): s.shelter(u, detour or s.j.fixes('shelter'))
        return s.step(u)
    def slip_away(s, u, k): return s.j.travel(u, s.j.way(k, s.cost, s.flagged, s.entry), s.cost, s.flagged)
    def walk(s, u, k):
        """Advances by one turn, then makes the most of the arrival: capture, drop, attack a neighbour."""
        role = s.role; d = s.approach(u, k)
        if u.aboard and u.model.airborne and (t := s.bearer(u)) and not t.acted: s.leave(t, u)
        if not s.slip_away(u, d): s.stay(u); return
        if u.model.capture and s.j.takeable(u.cell): s.j.do_capture(u); return
        if u.carrying and (q := s.unload(u, u.cell)): s.put(u, *q); s.stay(u); return
        if role == s.WITHDRAW: s.stay(u); return
        v = s.choose_neighbour(u, u.cell, s.second)
        if v and u.model.kind not in (TANK_DESTROYER, ANTITANK): s.do_attack(u, v)
        else: s.stay(u)
    def advance(s, u, k):
        """The invasion ($1DBC6): marches without attacking; then a transport sets its gun down at the front, or its flak if enemy planes are less than 10 cells away."""
        if k is not None: d = s.approach(u, k); s.slip_away(u, d); s.stay(u)
        p = next((p for _, p in u.hold if s.category(p.model) == 5), None) if u.carrying else None
        if not p: return
        if any(a.effectiveness[0] for a in p.model.weapons[:3]):
            if not any(v.in_play and not (v.side < 8 and s.j.side(v.side).allies & s.side.allies) and v.model.airborne and distance(u.x, u.y & 63, v.x & 63, v.y & 63) < 10 for v in s.j.units()): return
        elif not s.front[u.cell]: return
        c = s.drop_cell(u, u.y, u.x, 6)
        if c is not None: s.put(u, p, c); s.stay(u)
    def roll(s, u, k):
        """$1D5C0. A train that has arrived unloads up to four passengers."""
        s.set_goal(u, k); s.entry = costs(s.j, u.model.movement); s.trace_path(u)
        if s.slip_away(u, s.here) and u.cell == k:
            for q in range(4):
                c = s.drop_cell(u, u.y, u.x, 6)
                if c is None: break
                if s.j.m[u.a+10+q] < 64: s.put(u, s.j.unit(s.side.first_slot+s.j.m[u.a+10+q]), c)
        s.stay(u)

    # --- the passes already rewritten, turned into deeds ----------------------------------------------------------------------------------
    def stage(s, choose_action, distant=0):
        for u in s.j.army(s.side):
            if s.playable(u): s.take_action(u, choose_action(u, distant))
    def do_withdraw(s, u, distant):
        if not s.must_withdraw(u, s.depth): return None
        s.take(u); s.give_order(u, s.WITHDRAW); return s.head_for(s.choose(u, s.WITHDRAW, s.refuges(u), distant), distant)
    def withdrawal(s, distant):
        """Twice: first for this turn, then in distant view."""
        s.depth = distant; s.stage(s.do_withdraw, 0); s.stage(s.do_withdraw, 1)
    def long_range_fire(s, u, distant):
        if u.aboard or u.carrying: return None
        s.take(u); q = s.shot(u)
        if q: combat.fight(s.j, u, q[1], q[0])
    def make_capture(s, u, distant):
        if not u.model.capture and not s.infantry_transport(u): return None
        s.take(u); s.role = 1; scores = s.score_towns(u, distant); k = s.choose(u, 1, scores, distant)
        if k is None: return None
        if distant: return [('walk', k)]
        if not s.move(u, k): s.stay(u); return None
        if q := s.unload(u, u.cell): s.put(u, *q); s.stay(u)
        elif u.model.capture and s.j.takeable(u.cell): s.j.do_capture(u)
        else: s.stay(u)
    def on_foot(s, u, distant): return s.make_capture(u, distant) if u.model.capture else None
    def in_transport(s, u, distant): return s.make_capture(u, distant) if u.carrying and s.infantry_transport(u) else None
    def full(s):
        for distant in 0, 1: s.stage(s.refuel_now, distant)
    def refuel_now(s, u, distant):
        need = s.short_of(u)
        if not need: return None
        s.take(u); scores = s.supply_points(u, need); m = s.flagmap(u, distant); k = s.choose_where_to_board(u, scores, distant)
        if k is None: return None
        if distant: return [('walk', k)]
        boarded = s.before[k] & BOARDED
        if s.move(u, k) and boarded: s.j.board(u)
        else: s.stay(u)
    def choose_where_to_board(s, u, scores, distant):
        n = int.from_bytes(s.j.rom[0x20776+2*(s.j.m[0xCC16] & 7):0x20778+2*(s.j.m[0xCC16] & 7)], 'big') if distant else min(u.model.speed, u.fuel)
        s.role = 3; s.cost, s.before = reach(s.j, u.y & 63, u.x, u.model.movement, n, u); s.flagged = bytearray(q & ~2 | 1 if q & 2 else q for q in s.before); return s.best_cell(scores, s.flagged, 3)
    def attacks(s, second, distant):
        """After each deed in reach, it goes through its list again from the second unit."""
        s.second = second; s.j.m[0x85C] = second; l = s.j.army(s.side); i = 0
        while i < len(l):
            if s.playable(l[i]) and s.dares(l[i]) and s.one_attack(l[i], distant) and not distant: i = 0
            i += 1
    def one_attack(s, u, distant):
        s.take(u); k = s.choose(u, DO_ATTACK, s.score_targets(u, s.second, distant), 0) if not distant else s.choose(u, DO_ATTACK, s.score_targets(u, s.second, True), 1); fixed_gun = u.model.kind in (TANK_DESTROYER, ANTITANK)
        if fixed_gun and not distant: k = u.cell if s.choose_neighbour(u, u.cell, s.second) else None
        if k is None: return False
        v = s.choose_neighbour(u, k, s.second)
        if not v or distant: s.walk(u, k); return True
        if k != u.cell and (not s.move(u, k) or fixed_gun): s.stay(u); return True
        s.do_attack(u, v); return True
    def suppliers(s):
        s.covered = bytearray(4096)
        for u in s.j.army(s.side):
            if s.playable(u) and (a := s.supplier_on_the_way(u)): k = a[0][1]; s.take_action(u, a); s.cover(u, k)
    def pick_up(s, distant):
        """After each pickup, the whole army tries to board again."""
        for u in s.j.army(s.side):
            if s.playable(u) and (a := s.pickup(u, distant)): s.take_action(u, a); s.stage(s.boarding, distant)
    def heal(s):
        """End of withdrawal: at the base and complete, or at random, one time in two above half strength, one time in four below ($1E706)."""
        for u in s.j.army(s.side):
            if u.y == 255 or s.order(u) != s.WITHDRAW or u.strength < 4: continue
            if not s.own(u.cell) or not s.j.rom[s.table(0x1BE12, u.model.transport_class)+s.j.terrain(u.cell)[0]]: continue
            m = u.model.strength
            if u.strength >= m or (s.dice() & 15) < (8 if u.strength >= m >> 1 else 4): s.give_order(u, 0)
    def play(s):
        j = s.j; c = s.side; s.headquarters = c.y, c.x
        for f in (s.remove_engineers, s.remove_dry, s.remove_stranded): s.stage(f)
        j.m[0x85C] = s.second; j.refresh(); j.automatic_refuels(); evolutions(j); s.heal(); v = s.target_capital(); s.target = v and Goal(v); cost, _ = s.vacant(c.y, c.x, 5, 70); s.without_land = cost[(s.target.y & 63)*64+(s.target.x & 63)] == 255
        s.stage(s.garrison); s.withdrawal(0); s.stage(s.loadout); s.stage(s.engineers); s.stage(s.bombing); s.suppliers(); s.stage(s.long_range_fire); s.stage(s.release); s.stage(s.on_foot); s.full()
        if j.m[0xCC27]: s.attacks(0, 0); s.stage(s.reconnaissance, 1)
        s.attacks(0, 0); s.attacks(1, 0); s.stage(s.long_range_fire); s.stage(s.on_foot); s.stage(s.in_transport); s.stage(s.boarding); s.pick_up(0); s.stage(s.naval_landing); s.stage(s.air_transport); s.stage(s.merging)
        s.withdrawal(1); s.stage(s.engineers, 1); s.stage(s.bombing, 1); s.suppliers(); s.stage(s.on_foot, 1); s.stage(s.in_transport, 1); s.full(); s.stage(s.hold_line, 1); s.front = s.front_zone(); s.stage(s.invasion, 1)
        s.attacks(0, 1); s.attacks(1, 1); s.pick_up(1); s.stage(s.naval_landing, 1); s.stage(s.train, 1); s.stage(s.air_transport, 1); s.stage(s.follow_path, 1)
        s.buy(); s.stage(s.boarding, 0); s.stage(s.boarding, 1); s.buy(); j.m[0x85A] = s.alert; j.m[0x8E2] = int(s.some_places)
        for u in j.army(c):
            if u.in_play and s.order(u) not in (s.WITHDRAW, s.BRIDGE_ORDER): s.give_order(u, 0)
