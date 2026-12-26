'use strict';
/* Sound: the game's real Z80 program runs here, with a Z80, a YM2612 (FM) and an SN76489 (PSG) written for this page.
   Nothing is recorded: everything comes from the chosen ROM. Checked against the emulator by tests/test_sound.js. */
(function (root) {
/* ---------------------------------------------------------------- Z80: instructions, cycles; decoding by fields x, y, z */
const CYC = ('4 a 7 6 4 4 7 4 4 b 7 6 4 4 7 4 8 a 7 6 4 4 7 4 c b 7 6 4 4 7 4 7 a 10 6 4 4 7 4 7 b 10 6 4 4 7 4 7 a d 6 b b a 4 7 b d 6 4 4 7 4').split(' ').map(x => parseInt(x, 16));
class Z80 {
  constructor(read, write) { this.rd = read; this.wr = write; this.reset(); }
  reset() { Object.assign(this, { a: 0, f: 0, b: 0, c: 0, d: 0, e: 0, h: 0, l: 0, ix: 0, iy: 0, sp: 0, pc: 0, i: 0, r: 0, iff: 0, halt: 0, im: 0, wait: 0, s: [0, 0, 0, 0, 0, 0, 0, 0], t: 0 }); }
  next() { const v = this.rd(this.pc); this.pc = this.pc + 1 & 0xFFFF; return v; }
  word() { const l = this.next(); return l | this.next() << 8; }
  push(v) { this.sp = this.sp - 1 & 0xFFFF; this.wr(this.sp, v >> 8); this.sp = this.sp - 1 & 0xFFFF; this.wr(this.sp, v & 255); }
  pop() { const l = this.rd(this.sp); this.sp = this.sp + 1 & 0xFFFF; const h = this.rd(this.sp); this.sp = this.sp + 1 & 0xFFFF; return l | h << 8; }
  get hl() { return this.h << 8 | this.l; } set hl(v) { this.h = v >> 8 & 255; this.l = v & 255; }
  get bc() { return this.b << 8 | this.c; } set bc(v) { this.b = v >> 8 & 255; this.c = v & 255; }
  get de() { return this.d << 8 | this.e; } set de(v) { this.d = v >> 8 & 255; this.e = v & 255; }
  irq() { if (!this.iff || this.wait) return false; if (this.halt) { this.halt = 0; this.pc = this.pc + 1 & 0xFFFF; } this.iff = 0; this.push(this.pc); this.pc = 0x38; this.t += 13; return true; }
  sz(v) { return v & 0xA8 | (v ? 0 : 64); }
  par(v) { let p = v ^ v >> 4; p ^= p >> 2; p ^= p >> 1; return p & 1 ? 0 : 4; }
  alu(op, v) {
    const a = this.a; let r;
    switch (op) {
      case 0: case 1: { const c = op & this.f & 1; r = a + v + c; this.f = this.sz(r & 255) | (a ^ v ^ r) & 16 | ((a ^ r) & (v ^ r) & 128) >> 5 | r >> 8; this.a = r & 255; break; }
      case 2: case 3: case 7: { const c = op === 3 ? this.f & 1 : 0; r = a - v - c; this.f = this.sz(r & 255) | (a ^ v ^ r) & 16 | ((a ^ v) & (a ^ r) & 128) >> 5 | 2 | r >> 8 & 1; if (op === 7) this.f = this.f & ~40 | v & 40; else this.a = r & 255; break; }
      case 4: this.a = a & v; this.f = this.sz(this.a) | 16 | this.par(this.a); break;
      case 5: this.a = a ^ v; this.f = this.sz(this.a) | this.par(this.a); break;
      case 6: this.a = a | v; this.f = this.sz(this.a) | this.par(this.a);
    }
  }
  rot(y, v) {
    let r, c;
    switch (y) {
      case 0: c = v >> 7; r = v << 1 | c; break; case 1: c = v & 1; r = v >> 1 | c << 7; break; case 2: c = v >> 7; r = v << 1 | this.f & 1; break; case 3: c = v & 1; r = v >> 1 | (this.f & 1) << 7; break;
      case 4: c = v >> 7; r = v << 1; break; case 5: c = v & 1; r = v >> 1 | v & 128; break; case 6: c = v >> 7; r = v << 1 | 1; break; default: c = v & 1; r = v >> 1;
    }
    r &= 255; this.f = this.sz(r) | this.par(r) | c; return r;
  }
  cc(y) { const f = this.f; switch (y) { case 0: return !(f & 64); case 1: return !!(f & 64); case 2: return !(f & 1); case 3: return !!(f & 1); case 4: return !(f & 4); case 5: return !!(f & 4); case 6: return !(f & 128); default: return !!(f & 128); } }
  get(k, x) { switch (k) { case 0: return this.b; case 1: return this.c; case 2: return this.d; case 3: return this.e; case 4: return x ? this[x] >> 8 : this.h; case 5: return x ? this[x] & 255 : this.l; case 6: return this.rd(this.hl); default: return this.a; } }
  set(k, v, x) { switch (k) { case 0: this.b = v; break; case 1: this.c = v; break; case 2: this.d = v; break; case 3: this.e = v; break; case 4: if (x) this[x] = v << 8 | this[x] & 255; else this.h = v; break; case 5: if (x) this[x] = this[x] & 0xFF00 | v; else this.l = v; break; case 6: this.wr(this.hl, v); break; default: this.a = v; } }
  rp(p, x) { return p === 0 ? this.bc : p === 1 ? this.de : p === 2 ? x ? this[x] : this.hl : this.sp; }
  srp(p, v, x) { v &= 0xFFFF; if (p === 0) this.bc = v; else if (p === 1) this.de = v; else if (p === 2) { if (x) this[x] = v; else this.hl = v; } else this.sp = v; }
  add16(a, b) { const r = a + b; this.f = this.f & 196 | (a ^ b ^ r) >> 8 & 16 | r >> 16 & 1 | r >> 8 & 40; return r & 0xFFFF; }
  step() {
    this.wait = 0; if (this.halt) { this.t += 4; return; }
    let op = this.next(), x = null; this.r = this.r + 1 & 127 | this.r & 128;
    while (op === 0xDD || op === 0xFD) { x = op === 0xDD ? 'ix' : 'iy'; op = this.next(); this.t += 4; this.r = this.r + 1 & 127 | this.r & 128; }
    if (op === 0xCB) return this.cb(x); if (op === 0xED) return this.ed();
    const X = op >> 6, y = op >> 3 & 7, z = op & 7, p = y >> 1, q = y & 1;
    const at = () => { if (!x) return this.hl; const d = this.next() << 24 >> 24; this.t += 8; return this[x] + d & 0xFFFF; };
    if (X === 1) {
      if (op === 0x76) { this.halt = 1; this.pc = this.pc - 1 & 0xFFFF; this.t += 4; return; }
      if (y === 6) { this.t += 7; const m = at(); this.wr(m, this.get(z)); } else if (z === 6) { this.t += 7; this.set(y, this.rd(at())); } else { this.t += 4; this.set(y, this.get(z, x), x); } return;
    }
    if (X === 2) { if (z === 6) { this.t += 7; this.alu(y, this.rd(at())); } else { this.t += 4; this.alu(y, this.get(z, x)); } return; }
    if (X === 0) {
      this.t += CYC[op];
      switch (z) {
        case 0:
          if (y === 0) return; if (y === 1) { const s = this.s, a = this.a, f = this.f; this.a = s[0]; this.f = s[1]; s[0] = a; s[1] = f; return; }
          { const d = this.next() << 24 >> 24; if (y === 2) { this.b = this.b - 1 & 255; if (!this.b) return; } else if (y > 3 && !this.cc(y - 4)) return; this.pc = this.pc + d & 0xFFFF; if (y !== 3) this.t += 5; return; }
        case 1: if (q) { const v = this.add16(this.rp(2, x), this.rp(p, x)); this.srp(2, v, x); } else this.srp(p, this.word(), x); return;
        case 2:
          if (op === 0x22) { const n = this.word(), v = this.rp(2, x); this.wr(n, v & 255); this.wr(n + 1 & 0xFFFF, v >> 8); } else if (op === 0x2A) { const n = this.word(); this.srp(2, this.rd(n) | this.rd(n + 1 & 0xFFFF) << 8, x); }
          else if (op === 0x32) this.wr(this.word(), this.a); else if (op === 0x3A) this.a = this.rd(this.word()); else { const m = p ? this.de : this.bc; if (q) this.a = this.rd(m); else this.wr(m, this.a); } return;
        case 3: this.srp(p, this.rp(p, x) + (q ? -1 : 1), x); return;
        case 4: case 5: {
          const m = y === 6 ? at() : 0, v = y === 6 ? this.rd(m) : this.get(y, x), r = v + (z === 4 ? 1 : -1) & 255;
          this.f = this.f & 1 | this.sz(r) | (z === 4 ? (r & 15 ? 0 : 16) | (r === 128 ? 4 : 0) : ((r & 15) === 15 ? 16 : 0) | (r === 127 ? 4 : 0) | 2); if (y === 6) this.wr(m, r); else this.set(y, r, x); return; }
        case 6: if (y === 6) { const m = at(); if (x) this.t -= 3; this.wr(m, this.next()); } else this.set(y, this.next(), x); return;
        default: {
          const a = this.a, f = this.f; let r = a, c = f & 1;
          if (y < 4) { if (y === 0) { c = a >> 7; r = a << 1 | c; } else if (y === 1) { c = a & 1; r = a >> 1 | c << 7; } else if (y === 2) { r = a << 1 | c; c = a >> 7; } else { r = a >> 1 | c << 7; c = a & 1; } this.a = r & 255; this.f = f & 196 | this.a & 40 | c; return; }
          if (y === 4) { let d = 0; if (f & 16 || (a & 15) > 9) d = 6; if (c || a > 0x99) { d |= 0x60; c = 1; } r = (f & 2 ? a - d : a + d) & 255; this.f = this.sz(r) | this.par(r) | (a ^ r) & 16 | f & 2 | c; this.a = r; return; }
          if (y === 5) { this.a = a ^ 255; this.f = f & 197 | 18 | this.a & 40; } else if (y === 6) this.f = f & 196 | a & 40 | 1; else this.f = f & 196 | a & 40 | (f & 1 ? 16 : 1); return; }
      }
    }
    switch (z) {
      case 0: this.t += 5; if (this.cc(y)) { this.pc = this.pop(); this.t += 6; } return;
      case 1:
        if (!q) { this.t += 10; const v = this.pop(); if (p === 3) { this.a = v >> 8; this.f = v & 255; } else this.srp(p, v, x); return; }
        if (p === 0) { this.t += 10; this.pc = this.pop(); } else if (p === 1) { this.t += 4; const s = this.s, o = [this.b, this.c, this.d, this.e, this.h, this.l];[this.b, this.c, this.d, this.e, this.h, this.l] = s.slice(2); for (let k = 0; k < 6; k++) s[k + 2] = o[k]; } else if (p === 2) { this.t += 4; this.pc = x ? this[x] : this.hl; } else { this.t += 6; this.sp = x ? this[x] : this.hl; } return;
      case 2: { this.t += 10; const n = this.word(); if (this.cc(y)) this.pc = n; return; }
      case 3:
        if (y === 0) { this.t += 10; this.pc = this.word(); } else if (y === 2) { this.t += 11; this.next(); } else if (y === 3) { this.t += 11; this.next(); this.a = 255; }
        else if (y === 4) { this.t += 19; const v = this.pop(), o = this.rp(2, x); this.srp(2, v, x); this.push(o); } else if (y === 5) { this.t += 4; const d = this.de; this.de = this.hl; this.hl = d; } else { this.t += 4; this.iff = y === 7 ? 1 : 0; this.wait = 1; } return;
      case 4: { this.t += 10; const n = this.word(); if (this.cc(y)) { this.push(this.pc); this.pc = n; this.t += 7; } return; }
      case 5: if (!q) { this.t += 11; this.push(p === 3 ? this.a << 8 | this.f : this.rp(p, x)); } else { this.t += 17; const n = this.word(); this.push(this.pc); this.pc = n; } return;
      case 6: this.t += 7; this.alu(y, this.next()); return;
      default: this.t += 11; this.push(this.pc); this.pc = y * 8;
    }
  }
  cb(x) {
    let m = 0; if (x) m = this[x] + (this.next() << 24 >> 24) & 0xFFFF; const op = this.next(), X = op >> 6, y = op >> 3 & 7, z = x ? 6 : op & 7; if (!x) { this.r = this.r + 1 & 127 | this.r & 128; m = this.hl; }
    const v = z === 6 ? this.rd(m) : this.get(z);
    if (X === 1) { this.t += x ? 16 : z === 6 ? 12 : 8; const r = v & 1 << y; this.f = this.f & 1 | 16 | r & 128 | (r ? 0 : 68) | (z === 6 ? m >> 8 : v) & 40; return; }
    this.t += x ? 19 : z === 6 ? 15 : 8; const r = X === 0 ? this.rot(y, v) : X === 2 ? v & ~(1 << y) : v | 1 << y; if (z === 6) this.wr(m, r); else this.set(z, r);
  }
  ed() {
    const op = this.next(), y = op >> 3 & 7, z = op & 7, p = y >> 1, q = y & 1; this.r = this.r + 1 & 127 | this.r & 128;
    if (op >> 6 === 1) switch (z) {
      case 0: this.t += 12; if (y !== 6) this.set(y, 255); this.f = this.f & 1 | 172; return;
      case 1: this.t += 12; return;
      case 2: { this.t += 15; const a = this.hl, b = this.rp(p), c = this.f & 1, r = q ? a + b + c : a - b - c, w = r & 0xFFFF; this.f = w >> 8 & 168 | (w ? 0 : 64) | (a ^ b ^ r) >> 8 & 16 | (q ? (a ^ r) & (b ^ r) : (a ^ b) & (a ^ r)) >> 13 & 4 | (q ? 0 : 2) | r >> 16 & 1; this.hl = w; return; }
      case 3: { this.t += 20; const n = this.word(); if (q) this.srp(p, this.rd(n) | this.rd(n + 1 & 0xFFFF) << 8); else { const v = this.rp(p); this.wr(n, v & 255); this.wr(n + 1 & 0xFFFF, v >> 8); } return; }
      case 4: { this.t += 8; const v = this.a; this.a = 0; this.alu(2, v); return; }
      case 5: this.t += 14; this.pc = this.pop(); return;
      case 6: this.t += 8; this.im = y > 1 ? y - 1 : 0; return;
      default:
        if (y < 4) { this.t += 9; if (y === 0) this.i = this.a; else if (y === 1) this.r = this.a; else { this.a = y === 2 ? this.i : this.r; this.f = this.f & 1 | this.sz(this.a) | (this.iff ? 4 : 0); } return; }
        if (y < 6) { this.t += 18; const v = this.rd(this.hl), a = this.a; if (y === 4) { this.wr(this.hl, v >> 4 | (a & 15) << 4); this.a = a & 240 | v & 15; } else { this.wr(this.hl, v << 4 & 240 | a & 15); this.a = a & 240 | v >> 4; } this.f = this.f & 1 | this.sz(this.a) | this.par(this.a); return; } this.t += 8; return;
    }
    if (op >> 6 === 2 && y > 3 && z < 4) {
      const d = y & 1 ? -1 : 1; this.t += 16; let again = false;
      if (z === 0) { const v = this.rd(this.hl); this.wr(this.de, v); this.de = this.de + d & 0xFFFF; this.hl = this.hl + d & 0xFFFF; this.bc = this.bc - 1 & 0xFFFF; const n = v + this.a; this.f = this.f & 193 | n & 8 | n << 4 & 32 | (this.bc ? 4 : 0); again = this.bc !== 0; }
      else if (z === 1) { const v = this.rd(this.hl), r = this.a - v & 255, h = (this.a ^ v ^ r) & 16; this.hl = this.hl + d & 0xFFFF; this.bc = this.bc - 1 & 0xFFFF; this.f = this.f & 1 | r & 128 | (r ? 0 : 64) | h | 2 | (this.bc ? 4 : 0); again = this.bc !== 0 && r !== 0; }
      else { this.b = this.b - 1 & 255; this.hl = this.hl + d & 0xFFFF; this.f = this.sz(this.b) | 2; again = this.b !== 0; }
      if (y > 5 && again) { this.pc = this.pc - 2 & 0xFFFF; this.t += 5; } return;
    }
    this.t += 8;
  }
}
/* ---------------------------------------------------------------- YM2612: 6 voices of 4 operators, one pass every 144 clock ticks */
const SIN = new Uint16Array(256), EXP = new Uint16Array(256); for (let i = 0; i < 256; i++) { SIN[i] = Math.round(-Math.log2(Math.sin((2 * i + 1) * Math.PI / 1024)) * 256); EXP[i] = Math.round((2 ** (1 - (i + 1) / 256) - 1) * 1024); }
const DT = [0, '0 0 0 0 1 1 1 1 1 1 1 1 2 2 2 2 2 3 3 3 4 4 4 5 5 6 6 7 8 8 8 8', '1 1 1 1 2 2 2 2 2 3 3 3 4 4 4 5 5 6 6 7 8 8 9 10 11 12 13 14 16 16 16 16', '2 2 2 2 2 3 3 3 4 4 4 5 5 6 6 7 8 8 9 10 11 12 13 14 16 17 19 20 22 22 22 22'].map(x => x ? x.split(' ').map(Number) : Array(32).fill(0));
const STEP = ['01010101', '01011101', '01110111', '01111111', '11111111', '11121112', '12121212', '12221222', '22222222', '22242224', '24242424', '24442444', '44444444', '44484448', '48484848', '48884888', '88888888'].map(s => [...s].map(Number));
const LFO = [108, 77, 71, 67, 62, 44, 8, 5], AMS = [8, 3, 1, 0], S1 = ['77777777', '77777777', '77777711', '77771111', '77711110', '77110000', '77110000', '77110000'], S2 = ['77777777', '77772222', '77722277', '77227722', '77277727', '77727721', '77727721', '77727721'];
class YM2612 {
  constructor() { this.reset(); }
  reset() {
    this.ch = Array.from({ length: 6 }, () => ({ fn: 0, bl: 0, kc: 0, alg: 0, fb: 0, l: 1, r: 1, ams: 0, pms: 0, o0: 0, o1: 0, mem: 0, op: Array.from({ length: 4 }, () => ({ dt: 0, mul: 1, tl: 127, ks: 0, ar: 0, am: 0, d1: 0, d2: 0, sl: 0, rr: 0, ssg: 0, inv: 0, ph: 0, inc: 0, st: 0, eg: 1023, key: 0 })) }));
    this.addr = [0, 0]; this.hi = [0, 0]; this.hi3 = 0; this.f3 = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; this.mode = 0; this.lfo = 0; this.lfoOn = 0; this.lfoRate = 0; this.lfoC = 0; this.dac = 0; this.dacOn = 0; this.cnt = 0; this.div = 0; this.ta = 0; this.tb = 0; this.ca = 1024; this.cb = 256; this.bdiv = 0; this.flag = 0; this.left = 0; this.right = 0; this.seen = {};
  }
  freq(c, fn, bl) { c.fn = fn; c.bl = bl; c.kc = this.key(fn, bl); this.incs(c); }
  key(fn, bl) { const h = fn >> 7; return bl << 2 | (h < 7 ? 0 : h > 8 ? 3 : h - 6); }
  incOf(o, fn2, bl, kc) { let i = fn2 << bl >> 2; const d = DT[o.dt & 3][kc]; i = (o.dt & 4 ? i - d : i + d) & 0x1FFFF; return o.mul ? i * o.mul : i >> 1; }
  incs(c) { const k = this.ch.indexOf(c); c.op.forEach((o, n) => { const t = this.three(k, n); o.kc = t ? t[2] : c.kc; o.inc = this.incOf(o, (t ? t[0] : c.fn) << 1, t ? t[1] : c.bl, o.kc); }); }
  three(k, n) { return k === 2 && this.mode & 0xC0 && n < 3 ? this.f3[[1, 0, 2][[0, 2, 1][n]]] : null; }
  write(a, v) {
    if (!(a & 1)) { this.addr[a >> 1] = v; return; } const pt = a >> 1, r = this.addr[pt];
    if (r < 0x30) {
      if (pt) return;
      switch (r) {
        case 0x22: this.lfoOn = v & 8; this.lfoRate = LFO[v & 7]; if (!this.lfoOn) { this.lfo = 0; this.lfoC = 0; } break;
        case 0x24: this.ta = this.ta & 3 | v << 2; break; case 0x25: this.ta = this.ta & 0x3FC | v & 3; break; case 0x26: this.tb = v; break;
        case 0x27: { const o = this.mode; if (v & 1 && !(o & 1)) this.ca = 1024 - this.ta; if (v & 2 && !(o & 2)) { this.cb = 256 - this.tb; } if (v & 16) this.flag &= ~1; if (v & 32) this.flag &= ~2; this.mode = v; if ((o ^ v) & 0xC0) this.incs(this.ch[2]); break; }
        case 0x28: { const k = v & 7; if ((k & 3) === 3) break; const c = this.ch[k > 3 ? k - 1 : k];[4, 6, 5, 7].forEach((b, n) => this.gate(c.op[n], v >> b & 1)); break; }
        case 0x2A: this.dac = v - 128 << 6; break; case 0x2B: this.dacOn = v & 128;
      } return;
    }
    const k = r & 3; if (k === 3) return; const c = this.ch[pt * 3 + k], n = [0, 1, 2, 3][r >> 2 & 3], o = c.op[n];             /* register order: 1, 3, 2, 4 */
    switch (r >> 4) {
      case 3: o.dt = v >> 4 & 7; o.mul = v & 15; this.incs(c); break; case 4: o.tl = v & 127; break; case 5: o.ks = v >> 6; o.ar = v & 31; break; case 6: o.am = v & 128; o.d1 = v & 31; break; case 7: o.d2 = v & 31; break;
      case 8: o.sl = (v >> 4 === 15 ? 31 : v >> 4) << 5; o.rr = v & 15; if (o.st === 3 && o.eg >= o.sl) o.st = 2; break; case 9: o.ssg = v & 15; if (v & 8) this.seen.ssg = 1; break;
      case 10: if (r < 0xA4) this.freq(c, (this.hi[0] & 7) << 8 | v, this.hi[0] >> 3 & 7); else if (r < 0xA8) this.hi[0] = v; else if (r < 0xAC) { if (!pt) { const fn = (this.hi3 & 7) << 8 | v, bl = this.hi3 >> 3 & 7; this.f3[k] = [fn, bl, this.key(fn, bl)]; this.incs(this.ch[2]); } } else if (!pt) this.hi3 = v; break;
      case 11: if (r < 0xB4) { c.alg = v & 7; c.fb = v >> 3 & 7; } else { c.l = v >> 7; c.r = v >> 6 & 1; c.ams = v >> 4 & 3; c.pms = v & 7; }
    }
  }
  rate(o, r) { if (!r) return 0; return Math.min(63, r * 2 + (o.kc >> 3 - o.ks)); }
  gate(o, on) {
    if (on && !o.key) { o.ph = 0; o.inv = 0; if (this.rate(o, o.ar) >= 62) { o.eg = 0; o.st = o.sl ? 3 : 2; } else o.st = o.eg > 0 ? 4 : o.sl ? 3 : 2; }
    else if (!on && o.key && o.st) { if (o.ssg & 8 && (o.inv ^ o.ssg & 4)) o.eg = 512 - o.eg & 1023; o.st = 1; } o.key = on;
  }
  env(o) {                                                                    /* 4 attack, 3 decay, 2 sustain, 1 release, 0 silent */
    const r = this.rate(o, o.st === 4 ? o.ar : o.st === 3 ? o.d1 : o.st === 2 ? o.d2 : o.rr * 2 + 1); if (r < 2 || o.st === 4 && r > 61) return;                                     /* attack too fast midway: blocked */
   
    const sh = r < 48 ? 11 - (r >> 2) : 0; if (this.cnt & (1 << sh) - 1) return; const v = STEP[r < 48 ? r & 3 : r < 60 ? r - 44 : 16][this.cnt >> sh & 7];
    if (o.st === 4) { o.eg += ~o.eg * v >> 4; if (o.eg <= 0) { o.eg = 0; o.st = o.sl ? 3 : 2; } }
    else if (o.ssg & 8) { if (o.eg < 512) o.eg += 4 * v; if (o.st === 3 && o.eg >= o.sl) o.st = 2; if (o.st === 1 && o.eg >= 512) { o.eg = 1023; o.st = 0; } }
    else { o.eg += v; if (o.st === 3 && o.eg >= o.sl) o.st = 2; else if (o.eg >= 1023) { o.eg = 1023; if (o.st === 1) o.st = 0; } }
  }
  loop(o) { if (!(o.ssg & 8) || o.eg < 512 || o.st < 2) return; if (o.ssg & 1) { if (o.ssg & 2) o.inv = 4; if (o.st !== 4 && !(o.inv ^ o.ssg & 4)) o.eg = 1023; } else { if (o.ssg & 2) o.inv ^= 4; else o.ph = 0; if (o.st !== 4) { if (this.rate(o, o.ar) >= 62) { o.eg = 0; o.st = o.sl ? 3 : 2; } else o.st = 4; } } }
  out(o, mod, am) {
    let e = o.eg; if (o.ssg & 8 && o.st > 1 && (o.inv ^ o.ssg & 4)) e = 512 - e & 1023; e += o.tl << 3; if (o.am) e += am; if (e > 1023) e = 1023;
    const p = (o.ph >> 10) + mod & 1023, q = p & 256 ? 255 - (p & 255) : p & 255, x = SIN[q] + (e << 2), v = x >> 8 > 13 ? 0 : (EXP[x & 255] | 1024) << 2 >> (x >> 8); return p & 512 ? -v : v;
  }
  timers() {
    if (this.mode & 1 && --this.ca <= 0) { this.ca = 1024 - this.ta; if (this.mode & 4) this.flag |= 1; }
    if (++this.bdiv === 16) { this.bdiv = 0; if (this.mode & 2 && --this.cb <= 0) { this.cb = 256 - this.tb; if (this.mode & 8) this.flag |= 2; } }
  }
  clock() {
    this.timers(); const am = this.lfo < 64 ? (63 - this.lfo) * 2 : (this.lfo - 64) * 2, pm = this.lfo >> 2; let L = 0, R = 0;
    for (let k = 0; k < 6; k++) {
      const c = this.ch[k], [a, b, m, d] = c.op; let s;                         /* a: op 1, b: register +4 = op 3, m: register +8 = op 2, d: op 4 */
      for (const o of c.op) this.loop(o);
      if (k === 5 && this.dacOn) s = this.dac;
      else {
        const A = am >> AMS[c.ams], fbv = c.fb ? c.o0 + c.o1 >> 10 - c.fb : 0, mem = c.mem; c.o0 = c.o1; const x = c.o1 = this.out(a, fbv, A); let i2 = 0, i3 = 0, i4 = 0, y2, y3, y4;
        switch (c.alg) {
          case 0: i2 = x; i3 = mem; break; case 1: i3 = mem; break; case 2: i4 = x; i3 = mem; break; case 3: i2 = x; i4 = mem; break; case 4: i2 = x; break; case 5: i2 = x; i4 = x; i3 = mem; break; case 6: i2 = x;
        }
        y3 = this.out(b, i3 >> 1, A); y2 = this.out(m, i2 >> 1, A); if (c.alg < 5) i4 += y3; y4 = this.out(d, i4 >> 1, A);
        c.mem = c.alg === 1 ? x + y2 : c.alg === 5 ? x : y2; s = c.alg < 4 ? y4 : c.alg === 4 ? y2 + y4 : c.alg < 7 ? y2 + y3 + y4 : x + y2 + y3 + y4; s = s > 8191 ? 8191 : s < -8192 ? -8192 : s;
      }
      this.level[k] = Math.max(this.level[k] * .9995, Math.abs(s)); if (!this.mute[k]) { if (c.l) L += s; if (c.r) R += s; }
      const bend = c.pms && this.lfoOn; let sh = 0; if (bend) { let q = pm & 15; if (q & 8) q ^= 15; sh = q; }
      for (let n = 0; n < 4; n++) {
        const o = c.op[n]; let i = o.inc;
        if (bend) { const t = this.three(k, n); let fn = (t ? t[0] : c.fn), h = fn >> 4, f = (h >> +S1[c.pms][sh]) + (h >> +S2[c.pms][sh]); if (c.pms > 5) f <<= c.pms - 5; f >>= 2; i = this.incOf(o, (fn << 1) + (pm & 16 ? -f : f) & 0xFFF, t ? t[1] : c.bl, o.kc); }
        o.ph = o.ph + i & 0xFFFFF;
      }
    }
    if (++this.div === 3) { this.div = 0; this.cnt = this.cnt % 4095 + 1; for (const c of this.ch) for (const o of c.op) if (o.st) this.env(o); }
    if (this.lfoOn && ++this.lfoC >= this.lfoRate) { this.lfoC = 0; this.lfo = this.lfo + 1 & 127; }
    this.left = L; this.right = R;
  }
}
YM2612.prototype.level = [0, 0, 0, 0, 0, 0]; YM2612.prototype.mute = [0, 0, 0, 0, 0, 0];
/* ---------------------------------------------------------------- PSG: three square waves and a noise */
const VOL = Array.from({ length: 16 }, (_, i) => i === 15 ? 0 : 1400 * 10 ** (-i / 10));
class PSG {
  constructor() { this.r = [0, 15, 0, 15, 0, 15, 0, 15]; this.latch = 0; this.c = [0, 0, 0, 0]; this.o = [1, 1, 1, 1]; this.sh = 0x8000; this.frac = 0; this.level = [0, 0, 0, 0]; this.mute = [0, 0, 0, 0]; }
  write(v) { if (v & 128) { this.latch = v >> 4 & 7; const k = this.latch; this.r[k] = k & 1 || k === 6 ? v & 15 : this.r[k] & 0x3F0 | v & 15; } else { const k = this.latch; this.r[k] = k & 1 || k === 6 ? v & 15 : this.r[k] & 15 | (v & 63) << 4; } if (this.latch === 6) this.sh = 0x8000; }
  clock() {                                                                   /* 1008 master clock ticks = 4.2 PSG steps */
    this.frac += 1008; let s = 0, n = 0;
    while (this.frac >= 240) {
      this.frac -= 240; n++;
      for (let k = 0; k < 4; k++) {
        if (--this.c[k] <= 0) { if (k < 3) { this.c[k] = this.r[2 * k] || 1; this.o[k] ^= 1; if (this.r[2 * k] < 2) this.o[k] = 1; } else { const q = this.r[6] & 3; this.c[3] = q === 3 ? this.r[4] || 1 : 16 << q; this.o[3] ^= 1; if (this.o[3]) { const b = this.sh, w = this.r[6] & 4 ? (b ^ b >> 3) & 1 : b & 1; this.sh = b >> 1 | w << 15; } } }
        const v = VOL[this.r[2 * k + 1]], x = k < 3 ? this.o[k] ? v : -v : this.sh & 1 ? v : -v; if (!this.mute[k]) s += x;
      }
    }
    for (let k = 0; k < 4; k++) this.level[k] = Math.max(this.level[k] * .9995, VOL[this.r[2 * k + 1]]);
    return n ? s / n : 0;
  }
}
/* ---------------------------------------------------------------- the console, sound side */
const RATE = 53693175 / 1008, FRAME = 896040, AT = { driver: 0xC3E78, tables: 0xC4F8C, params: 0x534, pcm: 0xC57A4, pcmParams: [0x542, 0x546], bank: 0xC0000 };
class Machine {
  /* kind: 0 music driver ($3F2), 1 or 2 driver of the recorded sounds ($478, $4D6) */
  constructor(rom, kind = 0) {
    this.rom = rom; this.ram = new Uint8Array(0x2000); this.ym = new YM2612(); this.ym.level = [0, 0, 0, 0, 0, 0]; this.ym.mute = [0, 0, 0, 0, 0, 0]; this.psg = new PSG(); this.bank = 0; this.log = null; this.m = 0; this.vb = 0; this.n = 0;
    if (kind) { this.ram.set(rom.subarray(AT.pcm, AT.pcm + 0x161)); this.ram.set(rom.subarray(AT.pcmParams[kind - 1], AT.pcmParams[kind - 1] + 4), 0x1FF8); }
    else { this.ram.set(rom.subarray(AT.driver, AT.driver + 0x1115)); this.ram.set(rom.subarray(AT.tables, AT.tables + 0x819), 0x1200); this.ram.set(rom.subarray(AT.params, AT.params + 13), 0x1C00); }
    this.kind = kind; this.cpu = new Z80(a => this.read(a), (a, v) => this.write(a, v));
  }
  read(a) { if (a < 0x4000) return this.ram[a & 0x1FFF]; if (a >= 0x8000) return this.rom[this.bank << 15 | a & 0x7FFF] ?? 255; if (a < 0x6000) return this.ym.flag; return 255; }
  write(a, v) {
    if (a < 0x4000) this.ram[a & 0x1FFF] = v; else if (a < 0x6000) { this.log?.push([this.n, a & 3, v]); this.ym.write(a & 3, v); } else if (a < 0x6100) this.bank = (this.bank >> 1 | (v & 1) << 8) & 0x1FF; else if ((a & 0xFFF9) === 0x7F11) { this.log?.push([this.n, 4, v]); this.psg.write(v); }
  }
  send(id) { this.ram[this.kind ? 0x1FFF : 0x1C0A] = id; }
  tick() {                                                                    /* one pass of the YM2612: 1008 master clock ticks, 67.2 Z80 cycles */
    this.m += 1008; this.vb += 1008; if (this.vb >= FRAME) this.vb -= FRAME;
    const cpu = this.cpu; while (this.m > 0) { if (this.vb < 3420 && cpu.iff && !cpu.wait) cpu.irq(); const t = cpu.t; cpu.step(); this.m -= (cpu.t - t) * 15; }
    this.ym.clock(); this.n++; return this.psg.clock();
  }
  /* console output: sum of the two chips, then the filter that softens the treble (soft) */
  render(L, R) { const k = this.soft === false ? 0 : .655; let l = this.fl || 0, r = this.fr || 0; for (let i = 0; i < L.length; i++) { const p = this.tick() * 1.5; l = l * k + (this.ym.left + p) * (1 - k); r = r * k + (this.ym.right + p) * (1 - k); L[i] = l / 32768; R[i] = r / 32768; } this.fl = l; this.fr = r; }
}
root.SOUND = { Z80, YM2612, PSG, Machine, RATE, AT };
})(typeof window !== 'undefined' ? window : globalThis);
if (typeof module !== 'undefined') module.exports = globalThis.SOUND;
