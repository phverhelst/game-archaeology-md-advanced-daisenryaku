"""Does a map read from the cartridge then put back by engine/gamemap.py give the same memory as the game's own loading? And do both engines play it alike?
Usage: python3 tests/test_gamemap.py ROM"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', d) for d in ('engine', 'rules', 'tools')]
import gamemap, play, maps
from match import Match
e = Match(sys.argv[1]); wrong = 0; pieces = ((0xA000, 0xC800), (0xCC08, 0xCC0F), (0xCC14, 0xCC24), (0xCC2E, 0xCC30))
def departure(n, setter): e.begin(n, setter, 5); return bytes(e.ram)
for n in range(44):
    c = gamemap.fetch(e.rom, n); c['keep_slots'] = True; a, b = departure(n, None), departure(n, lambda m: gamemap.put(m, c)); d = [i for x, y in pieces for i in range(x, y) if a[i] != b[i] and not (0xB000 <= i < 0xC800 and a[i-(i-0xB000) % 24] == 255 == b[i-(i-0xB000) % 24])]
    d += [0xC800+32*k+i for k in range(8) for i in (*range(16), ) if a[0xC809+32*k] and a[0xC800+32*k+i] != b[0xC800+32*k+i]]
    faults, scores = gamemap.check(e.rom, c)
    if d or faults: print('scenario', n, ':', len(d), 'bytes', [hex(i) for i in d[:8]], faults[:3])
    wrong += bool(d or faults)
c = gamemap.fetch(e.rom, 0); x, y = [play.play(e, 0, lambda m: gamemap.put(m, c), 9, 4, engine)[1] for engine in ('cartridge', 'rules')]; same_ones = play.summary(e.rom, bytearray(x)) == play.summary(e.rom, bytearray(y)) and play.units(e.rom, bytearray(x)) == play.units(e.rom, bytearray(y)); wrong += not same_ones
print('44 maps put back; different loadings:', wrong-(not same_ones), '; both engines:', 'same game' if same_ones else 'MISMATCH', '; tables found by the search:', [(hex(a), n) for a, n, _ in maps.find(e.rom)]); sys.exit(bool(wrong))
