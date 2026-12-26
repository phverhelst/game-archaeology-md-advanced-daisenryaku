"""The engine seen from Python: e = Engine(ROM); e.load(ram, regs); e.run(pc, stops); e.call(routine). User guide: docs/engine.md
The memory belongs to the C library: one engine per process."""
import ctypes as C, hashlib, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import translate
S = {a: i for i, a in enumerate(translate.STOPS)}
class Engine:
    def __init__(self, rom, so=None):
        if not so:                                                            # rebuilt whenever the cartridge or the translator changes
            h = hashlib.sha256(b''.join(open(f, 'rb').read() for f in (rom, *(os.path.join(H, x) for x in ('translate.py', 'core.h', 'run.h'))))).hexdigest(); so, mark = (os.path.join(translate.BUILD, 'engine.'+x) for x in ('so', 'sha256'))
            if not (os.path.exists(so) and os.path.exists(mark) and open(mark).read() == h): translate.main(rom); open(mark, 'w').write(h)
        self.l = l = C.CDLL(so); l.eng_run.restype = C.c_uint32; l.eng_run.argtypes = [C.c_void_p, C.c_uint32, C.c_uint32, C.c_uint64]
        l.eng_ram.restype = l.eng_sram.restype = C.c_void_p; self.rom = open(rom, 'rb').read(); l.eng_rom(self.rom)
        self.ram = (C.c_uint8*0x10000).from_address(l.eng_ram()); self.r = (C.c_uint32*18)()
    def load(self, ram, regs): self.ram[:] = bytes(ram); self.r[:16] = [int(v) & 0xffffffff for v in regs[:16]]
    def run(self, pc, stops, budget=1 << 34):
        """Runs until one of the stops; returns its address."""
        pc = self.l.eng_run(self.r, pc, sum(1 << S[a] for a in stops), budget)
        if self.r[16]: raise RuntimeError({1: 'budget exhausted', 2: 'left the translated code'}[self.r[16]]+f' en {pc:#x}')
        return pc
    def call(self, to, regs=None, budget=1 << 30):
        """Calls a routine and waits for its return."""
        for k, v in (regs or {}).items(): self.r[(8 if k[0] == 'a' else 0)+int(k[1])] = v & 0xffffffff
        self.r[15] -= 4; a = self.r[15] & 0xffff
        for i in range(4): self.ram[a+i] = 0x00FFFFFE >> 24-8*i & 255
        return self.run(to, (), budget)
