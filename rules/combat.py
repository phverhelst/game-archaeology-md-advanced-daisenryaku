"""Combat ($D688 to $DA26), the ambush ($DA28) and bombing ($AEB8), in the game's order, randomness included.
The functions take a State from ruleset.py and modify it in place."""
from ruleset import *


def permitted(a, b, weather_now):
    """$DE4A. A plane does not fight in foul weather; without sun, planes and ground troops can no longer see each other; ships stay in port during a storm."""
    main_force = weather_now in (STORM, BLIZZARD)
    return not (a.airborne and main_force or weather_now and a.airborne != b.airborne or 37 <= a.kind <= 41 and main_force)
def rounds(j, weapon, target):
    """Rounds per vehicle: one half of the byte against planes, the other against everything else."""
    return weapon.rounds if target.target_class else j.rom[0x30D96+14*weapon.i+7] >> 4
def raw_damage(j, weapon, target): n = rounds(j, weapon, target)*weapon.effectiveness[target.target_class]; return n if j.fixes('byte') else n & 255
def retaliation(j, v, u):
    """The slot of the contact weapon that hurts most, or None ($DD7E). Bug: rounds × effectiveness is held in one byte."""
    if not permitted(v.model, u.model, j.weather_now): return None
    c = u.model.target_class; place, better = None, 0
    for k, a in enumerate(v.model.weapons):
        if a.reach >= 2 or not v.ammo(k) or 0x1A <= a.type < 0x1D and j.ground == 5: continue
        n = raw_damage(j, a, u.model)
        if n > better: place, better = k, n
    return place
def chance(j, u, weapon, v):
    """Chances in 100 that a round destroys a vehicle ($DEA0). Weather that forbids the attack cancels the effectiveness, but not the experience:
    only the computer gets there, when it judges a hidden unit from another one (bug `hidden`)."""
    a, b = u.model, v.model; c = b.target_class; force = max(0, (weapon.effectiveness[c] if permitted(a, b, j.weather_now) else 0)+u.experience//10-v.experience//20)
    armure = j.rom[0x2B1F2+34*b.i+(10 if a.target_class else 9)]; shelter = j.rom[0x2B18E+j.terrain(v.cell)[0]] if c and weapon.type != 0x1E else 0
    return min(100, (100-armure)*force*(100-shelter)//10000)
def experience(before, strength, left_over, own_chance, enemy_chance, enemy_strength, destroyed, enemy_experience):
    """$DF82. One learns by destroying, more against someone stronger or more experienced, and a little by being exposed."""
    if not left_over: return before
    g = ((enemy_chance//own_chance+10 & 255)+(enemy_experience >> 1) & 255)*destroyed//strength if own_chance else 0
    return min(250, before+((g & 255)+(enemy_strength*enemy_chance//strength >> 1) & 255))
def shots(j, n, p, target):
    """n rounds, one draw each, even when there is nothing left to hit."""
    for _ in range(n):
        j.draw()
        if j.low % 100 < p and target: target -= 1
    return target
def losses_aboard(j, t, n):
    """Each passenger keeps at most the vehicles left to the transport, twice that if it is a single piece or has fewer than 10 vehicles ($E012)."""
    if not t.carrying: return n
    if t.model.single_piece or t.model.strength < 10: n = n*2 & 255
    for _, p in t.hold:
        if n >= p.strength: continue
        if not n: p.y = 255
        p.strength = n; n = losses_aboard(j, p, n)
    return n


def fight(j, u, place, v):
    """u attacks v with the weapon in this slot."""
    j.break_alliance(v.side); a = u.weapon(place)
    if a.reach >= 2:
        v = j.fire_from_afar(u, place, v)                                                # it can scatter onto anyone
        if not v: j.finish(u); return
    else: u.set_ammo(place, u.ammo(place)-1)
    resolve(j, u, a, v, None if a.reach >= 2 else retaliation(j, v, u)); j.finish(u)
def ambush(j, u):
    """u runs into a hidden enemy: the most dangerous of its hidden neighbours fires, u does not answer."""
    worst, better = None, 0
    for v in j.units():
        if not v.in_play or j.active.allies >> (v.side & 7) & 1 or not v.flags & 128 or v.aboard or distance(u.x, u.y, v.x & 63, v.y & 63) != 1: continue
        k = retaliation(j, v, u)
        if k is not None and (n := raw_damage(j, v.model.weapons[k], u.model)) > better: worst, better = v, n
    if worst: resolve(j, u, None, worst, retaliation(j, worst, u)); j.finish(u)
def resolve(j, u, weapon, v, k):
    """The weapon with the higher precision fires first, and the other only retaliates with what it has left; when equal, both fire together."""
    b = None if k is None else v.model.weapons[k]
    if b: v.set_ammo(k, v.ammo(k)-1)
    n, m = u.strength, v.strength; pu, pv = chance(j, u, weapon, v) if weapon else 0, chance(j, v, b, u) if b else 0
    cu, cv = rounds(j, weapon, v.model) if weapon else 0, rounds(j, b, u.model) if b else 0; first, second = weapon.precision if weapon else 0, b.precision if b else 0
    if first > second: m2 = shots(j, n*cu, pu, m); n2 = shots(j, m2*cv, pv, n)
    elif first < second: n2 = shots(j, m*cv, pv, n); m2 = shots(j, n2*cu, pu, m)
    else: m2 = shots(j, n*cu, pu, m); n2 = shots(j, m*cv, pv, n)
    x = v.experience; u.experience = experience(u.experience, n, n2, pu, pv, m, m-m2, x); v.experience = experience(x, m, m2, pv, pu, n, n-n2, u.experience)
    for w, left_over in ((u, n2), (v, m2)):
        if not left_over: w.y = 255
        w.strength = left_over; losses_aboard(j, w, left_over)
    if not m2 and all(w.y == 255 for w in j.army(j.side(v.side))): j.eliminate(j.side(v.side), None)      # no unit left: the side disappears, its towns become neutral again


BOMB, ATOMIC, ROCKET_1, ROCKET_2, V1, V2 = 0x20, 0x21, 6, 7, 42, 43
def bomb_of(u): return next((k for t in (BOMB, ATOMIC, ROCKET_1, ROCKET_2) if (k := u.slot_of(t)) is not None), None)
def bomb(j, u):
    """Bombs the cell where the plane is. False if nothing happens. Each bomb that hits removes 20 durability."""
    k = u.cell; place = bomb_of(u)
    if u.model.kind == 11 and j.weather_now >= RAIN or place is None: return False
    if u.model.kind == V2: return False                                               # the V-2 asks for a target to be picked on screen
    if j.rom[0xAFFA+(j.cell(k) & 127)] > 127 or j.cell(k) & 127 == CELL_CAPITAL+j.active_side: return False
    strike(j, u, place, k); return True
def strike(j, u, place, k):
    a = u.model.weapons[place]; u.set_ammo(place, u.ammo(place)-1); n = j.nature(k); j.break_alliance(n & 15); p = a.precision*10+u.experience//10; before = left_over = j.durability(k)
    for _ in range(u.strength*a.rounds):
        j.draw()
        if j.low % 100 < p: left_over = max(0, left_over-20)
    j.set_durability(k, left_over); u.gain((before-left_over)//u.strength)
    if a.type == ATOMIC:
        for v in j.units():
            if v.in_play and not v.aboard and not v.model.airborne and not v.model.single_piece and distance(u.x, u.y, v.x, v.y) <= u.strength: j.remove(v)
        j.raze(u.x, u.y, u.strength); j.finish(u); return
    if u.model.kind == V1: u.y = 255
    if not left_over:
        j.put(k, j.rom[0xAFFA+(j.cell(k) & 127)]); loser = None
        if n & 0x70 == 0x20 and not j.move_headquarters(j.side(n & 15), elsewhere=False): loser = j.side(n & 15)
        else: loser = next((j.side(i) for i in range(8) if (j.side(i).y, j.side(i).x) == (k >> 6, k & 63)), None)
        if loser and not j.move_headquarters(loser, elsewhere=True): j.eliminate(loser, None)
    j.finish(u)
