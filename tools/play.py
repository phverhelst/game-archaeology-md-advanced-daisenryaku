"""Play games without a screen, with the cartridge or with the rewritten rules. User guide: docs/engine.md
    python3 tools/play.py ROM --trial large --games 4
    python3 tools/play.py ROM --scenario 36 --days 5 --json urals.json
    python3 tools/play.py ROM --map my-map.json --engine rules --fixes all"""
import sys, os, json, argparse, time
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path[:0] = [os.path.join(H, d) for d in ('engine', 'rules')]
import basic, gamemap as C
from match import Match, SIDE
from game import Game, State, ALL_FIXES
END = 0xB730


def summary(rom, ram):
    """What is on the field, side by side."""
    j = State(rom, ram); m = j.m; out = dict(date=f'19{m[0xCC14]:02}-{m[0xCC15]:02}-{m[0xCC16]:02}', days_left=m[0xCC18], sides={})
    for i in range(8):
        c = j.side(i); l = [u for u in j.army(c) if u.in_play] if c.team else []
        if c.slots: out['sides'][SIDE[i]] = dict(in_play=bool(c.team), funds=c.funds, units=len(l), vehicles=sum(u.strength for u in l), worth=sum(u.strength*u.model.vehicle_price for u in l), towns=sum(j.cell(k) < 128 and j.nature(k) in (0x80+i, 0x90+i, 0xA0+i, 0xB0+i) for k in range(4096)))
    return out
def units(rom, ram):
    j = State(rom, ram); return [dict(side=u.side, model=u.model.i, x=u.x, y=u.y & 63, vehicles=u.strength, fuel=u.fuel, ammo=[u.ammo(k) for k in range(4)], experience=u.experience, aboard=u.aboard) for i in range(8) if j.side(i).team for u in j.army(j.side(i)) if u.in_play]
def play(e, scenario, setter, seed, days=999, engine='cartridge', corrections=(), follow=None):
    """A game between computers. `follow(summary)` is called at each new day. Returns (finished, final 64 KB memory)."""
    pc = e.begin(scenario, setter, seed); beginning = day = e.ram[0xCC18]; p = Game(e.rom, bytearray(e.ram), corrections) if engine == 'rules' else None; follow_up = pc != END
    ram = lambda: p.m if p else bytearray(e.ram)
    while follow_up and beginning-ram()[0xCC18] < days:
        if p: follow_up = p.play_side()
        else: pc = e.step(pc); follow_up = pc != END
        if follow and ram()[0xCC18] != day: day = ram()[0xCC18]; follow(summary(e.rom, ram()))
    return not follow_up, bytes(ram())
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('rom'); q = a.add_mutually_exclusive_group(required=True)
    q.add_argument('--scenario', type=int, help='0 to 42'); q.add_argument('--trial', choices=('small', 'large', 'islands')); q.add_argument('--map', help='JSON file, see docs/maps.md')
    a.add_argument('--engine', choices=('cartridge', 'rules'), default='cartridge', help='the game\'s program translated (fast), or the rewritten rules (readable)'); a.add_argument('--fixes', default='', help='with the rewritten rules: all, or names from docs/bugs.md separated by commas')
    a.add_argument('--games', type=int, default=1); a.add_argument('--seed', type=int, default=1); a.add_argument('--days', type=int, default=999); a.add_argument('--json', help='writes the detail: summary of each day and units at the end'); o = a.parse_args()
    if o.fixes and o.engine != 'rules': a.error('fixes require --engine rules')
    corr = ALL_FIXES if o.fixes == 'all' else frozenset(filter(None, o.fixes.split(',')))
    if corr-ALL_FIXES: a.error('unknown fixes: '+', '.join(sorted(corr-ALL_FIXES)))
    e = Match(o.rom)
    if o.map:
        c = json.load(open(o.map, encoding='utf-8')); faults, _ = C.check(e.rom, c)
        if faults: print('Map refused:', *faults, sep='\n  '); sys.exit(1)
        departure = c['base'], lambda m: C.put(m, c)
    else: departure = (o.scenario, None) if o.trial is None else dict(small=(0, basic.lay), large=(basic.SCENARIO, basic.large), islands=(basic.SCENARIO, lambda m: basic.large(m, True)))[o.trial]
    detail = []
    for g in range(o.seed, o.seed+o.games):
        t = time.time(); l = []; finished, ram = play(e, *departure, g, o.days, o.engine, corr, l.append); b = summary(e.rom, ram)
        print(f"seed {g}: {'finished' if finished else 'stopped'} on {b['date']}, {b['days_left']} days left ({time.time()-t:.1f} s)")
        for n, q in b['sides'].items(): print(f"   {n:8} {q['units']:3} units {q['vehicles']:4} vehicles, worth {q['worth']:6}, {q['towns']:3} towns, funds {q['funds']:6}" if q['in_play'] else f'   {n:8} eliminated')
        detail.append(dict(seed=g, finished=finished, engine=o.engine, corrections=sorted(corr), by_day=l, end=b, units=units(e.rom, ram)))
    if o.json: json.dump(detail, open(o.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('detail:', o.json)
