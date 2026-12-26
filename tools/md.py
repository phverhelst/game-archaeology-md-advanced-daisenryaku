"""Drives the emulator from Python: run frames, press buttons, take pictures, read memory, trace code."""
import ctypes as C, os, struct
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = os.path.join(HERE, '..', 'build')
KEYS = dict(b=0, a=1, mode=2, start=3, up=4, down=5, left=6, right=7, c=8, y=9, x=10, z=11)
ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p); VID = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
SMP = C.CFUNCTYPE(None, C.c_int16, C.c_int16); BAT = C.CFUNCTYPE(C.c_size_t, C.POINTER(C.c_int16), C.c_size_t)
POL = C.CFUNCTYPE(None); INP = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
class Info(C.Structure): _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]

class MD:
    def __init__(self, rom, lib='md.so'):
        self.rom = open(rom, 'rb').read(); self.l = l = C.CDLL(os.path.join(BUILD, lib))
        self.keys = set(); self.pic = None; self.frame = 0
        def env(cmd, d):
            if cmd in (9, 31): C.cast(d, C.POINTER(C.c_char_p))[0] = BUILD.encode(); return True
            return cmd == 10
        def vid(p, w, h, pitch):
            if p and self.want: self.pic = np.frombuffer(C.string_at(p, pitch*h), '<u2').reshape(h, pitch//2)[:, :w].copy()
        def inp(port, dev, i, k): return int(port == 0 and k in self.keys)
        self.want = False
        self.cb = [ENV(env), VID(vid), SMP(lambda a, b: None), BAT(lambda p, n: n), POL(lambda: None), INP(inp)]
        for n, f in zip(('environment', 'video_refresh', 'audio_sample', 'audio_sample_batch', 'input_poll', 'input_state'), self.cb):
            getattr(l, 'retro_set_'+n)(f)
        l.retro_init(); path = C.create_string_buffer(rom.encode()); self.buf = C.create_string_buffer(self.rom, len(self.rom))
        assert l.retro_load_game(C.byref(Info(C.cast(path, C.c_char_p), C.cast(self.buf, C.c_void_p), len(self.rom), None)))
        l.retro_get_memory_data.restype = C.c_void_p; l.retro_serialize_size.restype = C.c_size_t
        self._ram = (C.c_uint8*0x10000).in_dll(l, 'work_ram')
    def run(self, n=1, *keys):
        self.keys = {KEYS[k] for k in keys}
        for i in range(n): self.want = i == n-1; self.l.retro_run(); self.frame += 1
        self.keys = set()
    def tap(self, key, hold=4, wait=20): self.run(hold, key); self.run(wait)
    def ram(self): return np.frombuffer(self._ram, 'u1').reshape(-1, 2)[:, ::-1].reshape(-1).copy()   # stored byte-swapped
    def poke(self, a, *v):
        for i, x in enumerate(v): self._ram[((a+i) & 0xffff) ^ 1] = x
    def arr(self, name, n, t=C.c_uint8): return np.frombuffer((t*n).in_dll(self.l, name), dtype=np.dtype(t)).copy()
    def shot(self, f=None):
        p = self.pic.astype(int); im = np.dstack([(p >> 11 & 31)*255//31, (p >> 5 & 63)*255//63, (p & 31)*255//31]).astype('u1')
        im = Image.fromarray(im)
        if f: im.save(f)
        return im
    def save(self):
        n = self.l.retro_serialize_size(); b = C.create_string_buffer(n); assert self.l.retro_serialize(b, C.c_size_t(n)); return b.raw
    def load(self, s): assert self.l.retro_unserialize(s, C.c_size_t(len(s)))
    def trace(self, on=1): self.l.tr_on(on)
    def watch(self, lo=0, hi=0):
        C.c_uint32.in_dll(self.l, 'tr_watch_lo').value = lo; C.c_uint32.in_dll(self.l, 'tr_watch_hi').value = hi
    def log(self): n = C.c_uint32.in_dll(self.l, 'tr_nlog').value; return self.arr('tr_log', 65536*4, C.c_uint32).reshape(-1, 4)[:n]
    def brk(self, *pcs):
        a = (C.c_uint32*16).in_dll(self.l, 'tr_brk')
        for i, p in enumerate(pcs): a[i] = p
        C.c_uint32.in_dll(self.l, 'tr_nbrk').value = len(pcs)
    def detour(self, at, to, d0=0):
        """Next time the program reaches `at`, send it to `to` with D0 = d0 (needs trace on)."""
        for n, v in (('tr_jump_to', to), ('tr_jump_d0', d0), ('tr_jump_at', at)): C.c_uint32.in_dll(self.l, n).value = v
    def call(self, to, regs=None, stops=(), at=0x5AC6, limit=60):
        """Calls routine `to` from the main loop with registers {'d0': …, 'a5': …}; runs until it returns or reaches one of `stops`.
        Returns (address reached, 16 registers, RAM at that moment). The machine is left as is: reload a state afterwards."""
        idle = self.rom.index(b'\x60\xfe'); idle += idle & 1; ret = idle                       # an endless loop in the ROM as return address
        while self.rom[ret:ret+2] != b'\x60\xfe' or ret & 1: ret = self.rom.index(b'\x60\xfe', ret+1)
        g = lambda n, t=C.c_uint32: t.in_dll(self.l, n); mask = 0; rr = g('tr_call_regs', C.c_uint32*15)
        for k, v in (regs or {}).items(): i = int(k[1]) + 8*(k[0] == 'a'); rr[i] = v & 0xffffffff; mask |= 1 << i
        st = (*stops, ret); ss = g('tr_stop', C.c_uint32*4)
        for i, v in enumerate(st): ss[i] = v
        for n, v in (('tr_nstop', len(st)), ('tr_stopped', 0), ('tr_call_mask', mask), ('tr_call_to', to), ('tr_call_ret', ret), ('tr_call_at', at)): g(n).value = v
        self.trace(1)
        for _ in range(limit):
            self.l.retro_run()
            if g('tr_stopped').value: break
        self.seed = g('tr_call_seed').value                                                # random state when the call began
        self.trace(0); g('tr_call_at').value = 0; g('tr_nstop').value = 0
        ram = self.arr('tr_snap', 0x10000).reshape(-1, 2)[:, ::-1].reshape(-1)
        return g('tr_stopped').value, [int(x) for x in self.arr('tr_stop_regs', 16, C.c_uint32)], ram
    def regs(self): n = C.c_uint32.in_dll(self.l, 'tr_nregs').value; return self.arr('tr_regs', 4096*18, C.c_uint32).reshape(-1, 18)[:n]

class Dis:
    def __init__(self, rom, lib='md.so'):
        self.l = C.CDLL(os.path.join(BUILD, 'm68kdis.so')); d = open(rom, 'rb').read(); self.l.dis_load(d, len(d))
    def one(self, a):
        b = C.create_string_buffer(200); n = self.l.dis_one(int(a), b); return n & 0xffff, b.value.decode()
    def show(self, a, n=40):
        for _ in range(n):
            k, t = self.one(a); print('%06x  %s' % (a, t)); a += k
