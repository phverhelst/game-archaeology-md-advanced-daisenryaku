"""What happens between two turns: income, weather, new models, evolutions."""
from ruleset import *
MODELS, NATIONS, LINEAGES = 0x280EC, 0x99AA, 0xA2F4                                    # production records, who builds what, length of the lineages
AVAILABLE, REPLACED = 1, 3
word = lambda b, a: b[a] << 8 | b[a+1]


def income(j, c):
    """The durability of its towns and capitals ($F6BC). Airfields and ports bring in nothing."""
    n = rank = 0
    for k in j.m[MAP:MAP+4096]:
        if k < 128 and j.rom[0x19B7C+k]: n += j.m[DURABILITY+rank] if j.rom[0x19B7C+k] in (TOWN+c.i, CAPITAL+c.i) else 0; rank += 1
    return n
def next_morning(year, month, day):
    last = (31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[month-1]
    return (year, month, day+1) if day < last else (year, month+1, 1) if month < 12 else (year+1, 1, 1)
def weather(j):
    """Tomorrow's sky depends on today's, on the climate and on the month; the ground remembers bad weather ($8DA2)."""
    m, r = j.m, j.rom; i = m[0xCC2E]*12+m[0xCC15]-1; m[0xCC2D] = r[0x8F46+i]; t = r[0x8F0A+i]; d = j.low % 200
    k = 0 if d < t else 1 if d < 2*t else 2 if d < 100+t else 3; sky = m[0xCC1F] = r[0x8F82+4*m[0xCC1F]+k]; m[0xCC2C] = min(12, max(0, m[0xCC2C]+sky-1)); g = m[0xCC2C]//3; without_snow = m[0xCC2D]
    m[0xCDAB] = 0 if not m[0xCC26] or not g else min(2, g) if without_snow else min(5, g+2); m[0xCDAA] = 0 if not m[0xCC26] else sky if without_snow or sky < 2 else sky+2
def next_day(j):
    """$8D5E. False if it was the last day."""
    m = j.m; m[0xCC18] = m[0xCC18]-1 & 255
    if not m[0xCC18]: return False
    if m[0xCC2F]: m[0xCC2F] -= 1
    for a in range(DURABILITY, DURABILITY+256):
        if m[a] < 100: m[a] = min(100, m[a]+10)
    m[0xCC14:0xCC17] = bytes(next_morning(*m[0xCC14:0xCC17])); weather(j); j.thaw()
    for i in range(8): j.side(i).funds += income(j, j.side(i))
    return True

# --- the models: two bits each from $FFCA00 ------------------------------------------------------------------------------------
def status(j, i): return j.m[0xCA00+(i >> 2)] >> 2*(i & 3) & 3
def flag(j, i, v): a = 0xCA00+(i >> 2); j.m[a] = j.m[a] & ~(3 << 2*(i & 3)) & 255 | v << 2*(i & 3)
def allowed(j, c, i):
    """Its nation builds it, and the scenario allows that kind."""
    g = j.rom[0x2B1F2+34*i+22]; return bool(int.from_bytes(j.rom[NATIONS+4*j.rom[MODELS+12*i+6]:NATIONS+4*j.rom[MODELS+12*i+6]+4], 'big') >> c.nation & 1 and j.m[0xCC09+(g >> 3)] >> (g & 7) & 1)
def catalogue(j, c):
    """Four slots per kind: the most advanced models of each lineage ($989A)."""
    r = j.rom; A = [0xFFFF]*256; room = LINEAGES+44*c.nation
    for i in range(690):
        rank, g = r[MODELS+12*i], r[0x2B1F2+34*i+22]
        if status(j, i) != AVAILABLE or rank > 127 or not allowed(j, c, i): continue
        if A[4*g] < 0x8000:
            rank = rank-r[MODELS+12*A[4*g]] & 255
            if rank > 127: continue
        n = r[room+g]
        if not n: continue
        while rank >= n: A[4*g:4*g+n] = A[4*g+1:4*g+n]+[0xFFFF]; rank -= 1
        if A[4*g+rank] > 0x7FFF or word(r, MODELS+12*i+4) >= word(r, MODELS+12*A[4*g+rank]+4): A[4*g+rank] = i
    return A
def write_catalogue(j, A): j.m[0x9E00:0xA000] = b''.join(v.to_bytes(2, 'big') for v in A)
def read_catalogue(j): return [word(j.m, 0x9E00+2*i) for i in range(256)]
def research(j, c):
    """The computer develops the models whose time has come, on random days of the month, and pays for them ($93FC).
    Nothing if a player has the same nation. For a player, the game asks the question: not handled here."""
    r, m = j.rom, j.m; A = read_catalogue(j); left_over = 29-m[0xCC16]; room = LINEAGES+44*c.nation; alone = not any(j.side(i).nation == c.nation and j.side(i).team == 1 for i in range(8))
    for i in range(690):
        e, g = MODELS+12*i, r[0x2B1F2+34*i+22]; rank = r[e]
        if status(j, i) or word(m, 0xCC14) < word(r, e+4) or left_over <= 0 or j.high % left_over or not allowed(j, c, i): continue
        former = word(r, e+8)
        if former < 0x8000 and status(j, former) not in (AVAILABLE, REPLACED) or r[e+10] & m[0xCC08] != r[e+10]: continue
        place, mode = None, 3
        if rank < 128:
            if A[4*g] < 0x8000:
                rank = rank-r[MODELS+12*A[4*g]] & 255
                if rank > 127: continue
            n = r[room+g]
            if not n or rank and (rank-1 >= n or A[4*g+rank-1] > 0x7FFF): continue
            if rank >= n: mode = 0x80
            else: place = 4*g+rank; mode = 0 if A[place] > 0x7FFF else 3
            if not alone: continue
            if word(r, e+2) > c.funds: flag(j, i, mode & 3); continue
            c.funds -= word(r, e+2)
            if mode < 128 and A[place] < 0x8000: flag(j, A[place], REPLACED)
        flag(j, i, AVAILABLE); A = catalogue(j, c); write_catalogue(j, A)

# --- 進化, moving on to the next model ($EF30, $EFF8) ---------------------------------------------------------------------------------
def evolution(j, u):
    """(model, price) of the possible evolution, or None: at the base, 250 experience, no passenger, enough to pay the difference with half the old price."""
    if (j.base(u) or ('',))[0] != 'base': return None
    goal = j.rom[MODELS+12*u.model.i+1]; row = read_catalogue(j)[4*u.model.kind:4*u.model.kind+4]
    if goal > 127 or row[0] > 0x7FFF: return None
    k = goal-j.rom[MODELS+12*row[0]]; k = 0 if k & 128 else k & 255
    if k > 3 or u.experience != 250 or u.carrying or row[k] > 0x7FFF: return None
    price = (j.model(row[k]).vehicle_price-u.model.vehicle_price//2 & 0xFFFF)*u.strength
    return None if price > j.active.funds else (row[k], price)
def evolve(j, u, model, price):
    """The new model arrives full, but experience starts again from zero."""
    j.active.funds -= price; j.m[u.a+2], j.m[u.a+3] = model >> 8, model & 255; u.flags &= 0x9F; m = u.model
    for k, a in enumerate(m.weapons): u.set_ammo(k, a.ammo[0])
    u.fuel = m.fuel; u.experience = 0; j.finish(u); u.fuel = m.fuel
def evolutions(j):
    """The computer evolves as soon as it can ($EE48)."""
    for u in j.army(j.active):
        j.take(u)
        if u.in_play and not u.acted:
            j.take(u, True)
            if e := evolution(j, u): evolve(j, u, *e)
