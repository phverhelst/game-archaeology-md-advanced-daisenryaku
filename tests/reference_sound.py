"""Plays each sound in the emulator, records everything the Z80 writes to the chips and saves the result.
Writes build/sound.json and build/sound.raw, read by tests/test_sound.js. Usage: python3 tests/reference_sound.py ROM [seconds]"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'tools'))
from md import *
m = MD(sys.argv[1]); T = float(sys.argv[2]) if len(sys.argv) > 2 else 20; pcm = bytearray(); on = [0]
def batch(p, n):
    if on[0]: pcm.extend(C.string_at(p, 4*n))
    return n
m.bat = BAT(batch); m.l.retro_set_audio_sample_batch(m.bat); m.l.retro_get_system_av_info.argtypes = [C.c_void_p]
av = (C.c_double*8)(); m.l.retro_get_system_av_info(av); rates = [x for x in av if 8000 < x < 200000]
z = (C.c_uint8*0x2000).in_dll(m.l, 'zram'); n = C.c_uint32.in_dll(m.l, 'snd_n'); tag = C.c_uint32.in_dll(m.l, 'snd_tag'); log = (C.c_uint32*(3 << 20)).in_dll(m.l, 'snd_log')
m.run(2460); m.tap('start', 4, 120); s = m.save(); out = []; pos = 0; m.l.snd_on(1)
for i in [*range(0x81, 0x8B), *range(0x90, 0xB7), *range(0xD0, 0xD2)]:
    m.load(s); n.value = 0; tag.value = 0; pcm.clear(); on[0] = 1; z[0x1C0A] = i
    for f in range(int(60*(T if i < 0x90 else 4))): tag.value = f; m.run(1)
    on[0] = 0; a = np.frombuffer(log, 'u4', 3*n.value).reshape(-1, 3); out.append(dict(id=i, port=a[:, 0].tolist(), val=a[:, 1].tolist(), frame=a[:, 2].tolist(), at=pos, len=len(pcm)//4)); pos += len(pcm)//4
    with open(os.path.join(BUILD, 'sound.raw'), 'wb' if i == 0x81 else 'ab') as h: h.write(pcm)
m.l.snd_on(0); json.dump(dict(rate=rates, sounds=out), open(os.path.join(BUILD, 'sound.json'), 'w')); print(len(out), 'sounds recorded,', rates)
