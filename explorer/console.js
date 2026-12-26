/* A Mega Drive reduced to the essentials: 68000 processor and video processor, to replay the cartridge's scenes in the page.
   Time is not simulated to the cycle: a frame begins when the program calls WaitFrame ($5AC6). */
(function (root) {
'use strict';
const S8 = v => v << 24 >> 24, S16 = v => v << 16 >> 16, MASK = [255, 65535, 4294967295], TOP = [7, 15, 31], LEN = [1, 2, 4];
class CPU {
  constructor(bus) { this.b = bus; this.r = new Uint32Array(16); this.pc = 0; this.x = this.n = this.z = this.v = this.c = 0; }
  get ccr() { return this.x << 4 | this.n << 3 | this.z << 2 | this.v << 1 | this.c; }
  set ccr(q) { this.x = q >> 4 & 1; this.n = q >> 3 & 1; this.z = q >> 2 & 1; this.v = q >> 1 & 1; this.c = q & 1; }
  f16() { const v = this.b.r16(this.pc); this.pc += 2; return v; }
  f32() { return (this.f16() << 16 | this.f16()) >>> 0; }
  rd(a, z) { return z === 0 ? this.b.r8(a) : z === 1 ? this.b.r16(a) : (this.b.r16(a) << 16 | this.b.r16(a + 2)) >>> 0; }
  wr(a, z, v) { if (z === 0) this.b.w8(a, v & 255); else if (z === 1) this.b.w16(a, v & 65535); else { this.b.w16(a, v >>> 16); this.b.w16(a + 2, v & 65535); } }
  push(v) { this.r[15] -= 4; this.wr(this.r[15], 2, v); }
  pop() { const v = this.rd(this.r[15], 2); this.r[15] += 4; return v; }
  index(base) { const e = this.f16(), k = this.r[e >> 12]; return (base + S8(e) + (e & 0x800 ? k | 0 : S16(k))) >>> 0; }
  addr(m, n, z) { const r = this.r, a = 8 + n;                                 /* address of an operand in memory */
    switch (m) {
      case 2: return r[a];
      case 3: { const v = r[a]; r[a] += z === 0 && n === 7 ? 2 : LEN[z]; return v; }
      case 4: r[a] -= z === 0 && n === 7 ? 2 : LEN[z]; return r[a];
      case 5: return (r[a] + S16(this.f16())) >>> 0;
      case 6: return this.index(r[a]);
      default: if (n === 0) return S16(this.f16()) >>> 0; if (n === 1) return this.f32(); { const p = this.pc; if (n === 2) return (p + S16(this.f16())) >>> 0; if (n === 3) return this.index(p); if (n === 4) { this.pc += z === 2 ? 4 : 2; return z === 0 ? p + 1 : p; } } throw Error('mode ' + m + n);
    } }
  get(m, n, z) { if (m < 2) return (this.r[m * 8 + n] & MASK[z]) >>> 0; return this.rd(this.addr(m, n, z), z); }
  setD(n, z, v) { this.r[n] = z === 2 ? v : z === 1 ? this.r[n] & 0xffff0000 | v & 65535 : this.r[n] & 0xffffff00 | v & 255; }
  logic(v, z) { this.n = v >>> TOP[z] & 1; this.z = v ? 0 : 1; this.v = this.c = 0; }
  add(s, d, z) { const r = ((s + d) % 4294967296 & MASK[z]) >>> 0; this.c = r < s ? 1 : 0; this.v = ((s ^ r) & (d ^ r)) >>> TOP[z] & 1; this.n = r >>> TOP[z] & 1; this.z = r ? 0 : 1; return r; }
  sub(s, d, z) { const r = ((d - s) & MASK[z]) >>> 0; this.c = s > d ? 1 : 0; this.v = ((s ^ d) & (r ^ d)) >>> TOP[z] & 1; this.n = r >>> TOP[z] & 1; this.z = r ? 0 : 1; return r; }
  cond(k) { const { n, z, v, c } = this; switch (k) { case 0: return true; case 1: return false; case 2: return !c && !z; case 3: return !!(c || z); case 4: return !c; case 5: return !!c; case 6: return !z; case 7: return !!z; case 8: return !v; case 9: return !!v; case 10: return !n; case 11: return !!n; case 12: return n === v; case 13: return n !== v; case 14: return !z && n === v; default: return !!z || n !== v; } }
  rmw(m, n, z, f) { if (m === 0) this.setD(n, z, f((this.r[n] & MASK[z]) >>> 0)); else { const a = this.addr(m, n, z); this.wr(a, z, f(this.rd(a, z))); } }
  shift(kind, left, k, v, z) { const M = MASK[z], T = TOP[z]; v = v >>> 0; this.v = 0; if (!k) { this.c = kind === 2 ? this.x : 0; this.n = v >>> T & 1; this.z = v ? 0 : 1; return v; }
    for (; k--;) { const o = v; if (left) { const b = v >>> T & 1; v = (v << 1 & M | (kind === 3 ? b : kind === 2 ? this.x : 0)) >>> 0; this.c = b; if (kind === 0) this.v |= (o ^ v) >>> T & 1; } else { const b = v & 1; v = (v >>> 1 | (kind === 3 ? b : kind === 2 ? this.x : kind === 0 ? o >>> T & 1 : 0) << T) >>> 0; this.c = b; } if (kind !== 3) this.x = this.c; }
    this.n = v >>> T & 1; this.z = v ? 0 : 1; return v; }
  step() {
    const at = this.pc, op = this.f16(), r = this.r, m = op >> 3 & 7, n = op & 7, q = op >> 9 & 7, z = op >> 6 & 3;
    switch (op >> 12) {
      case 0: {
        if (op & 0x100 || (op & 0xF00) === 0x800) {                            /* bits */
          const b = op & 0x100 ? r[q] : this.f16(), t = op >> 6 & 3, w = m === 0 ? 31 : 7, k = (1 << (b & w)) >>> 0; if (m === 1) throw Error('movep');
          if (m === 0) { const d = r[n]; this.z = d & k ? 0 : 1; if (t) r[n] = t === 1 ? d ^ k : t === 2 ? d & ~k : d | k; }
          else { const a = this.addr(m, n, 0), d = this.b.r8(a); this.z = d & k ? 0 : 1; if (t) this.b.w8(a, (t === 1 ? d ^ k : t === 2 ? d & ~k : d | k) & 255); } return; }
        const s = z === 2 ? this.f32() : z === 1 ? this.f16() : this.f16() & 255;
        if (m === 7 && n === 4) { this.ccr = q === 0 ? this.ccr | s : q === 1 ? this.ccr & s : this.ccr ^ s; return; }
        if (q === 6) { this.sub(s, this.get(m, n, z), z); return; }
        this.rmw(m, n, z, d => { let v; if (q === 2 || q === 3) { v = q === 3 ? this.add(s, d, z) : this.sub(s, d, z); this.x = this.c; } else { v = (q === 0 ? d | s : q === 1 ? d & s : d ^ s) >>> 0; this.logic(v, z); } return v; }); return; }
      case 1: case 2: case 3: {
        const t = [0, 0, 2, 1][op >> 12], v = this.get(m, n, t), M = op >> 6 & 7;
        if (M === 1) { r[8 + q] = t === 1 ? S16(v) : v; return; }
        if (M === 0) this.setD(q, t, v); else this.wr(this.addr(M, q, t), t, v); this.logic(v, t); return; }
      case 4: {
        if ((op & 0x1C0) === 0x1C0) { r[8 + q] = this.addr(m, n, 2); return; }
        if ((op & 0xFB80) === 0x4880 && m > 1) { const L = op & 0x40 ? 2 : 1, list = this.f16(), k = LEN[L];
          if (op & 0x400) { let a = m === 3 ? r[8 + n] : this.addr(m, n, L); for (let i = 0; i < 16; i++) if (list >> i & 1) { const v = this.rd(a, L); r[i] = L === 1 ? S16(v) : v; a += k; } if (m === 3) r[8 + n] = a; }
          else if (m === 4) { let a = r[8 + n]; for (let i = 0; i < 16; i++) if (list >> i & 1) { a -= k; this.wr(a >>> 0, L, r[15 - i]); } r[8 + n] = a; }
          else { let a = this.addr(m, n, L); for (let i = 0; i < 16; i++) if (list >> i & 1) { this.wr(a, L, r[i]); a += k; } } return; }
        switch (op & 0xFC0) {
          case 0x0C0: { const v = 0x2300 | this.ccr; if (m === 0) this.setD(n, 1, v); else this.wr(this.addr(m, n, 1), 1, v); return; }
          case 0x4C0: case 0x6C0: this.ccr = this.get(m, n, 1); return;
          case 0xE80: { const a = this.addr(m, n, 2); this.push(this.pc); this.pc = a; return; }
          case 0xEC0: this.pc = this.addr(m, n, 2); return;
          case 0x840: if (m === 0) { r[n] = r[n] << 16 | r[n] >>> 16; this.logic(r[n], 2); } else this.push(this.addr(m, n, 2)); return;
          case 0x880: { const v = S8(r[n]) & 65535; this.setD(n, 1, v); this.logic(v, 1); return; }
          case 0x8C0: r[n] = S16(r[n]); this.logic(r[n], 2); return;
          case 0xAC0: this.rmw(m, n, 0, d => { this.logic(d, 0); return d | 128; }); return;
          case 0xE40: if (m === 2) { this.push(r[8 + n]); r[8 + n] = r[15]; r[15] += S16(this.f16()); return; } if (m === 3) { r[15] = r[8 + n]; r[8 + n] = this.pop(); return; }
            switch (op) { case 0x4E70: case 0x4E71: return; case 0x4E73: case 0x4E77: this.ccr = this.rd(r[15], 1); r[15] += 2; this.pc = this.pop(); return; case 0x4E75: this.pc = this.pop(); return; } break;
        }
        const k = op >> 8 & 15;
        if (k === 0) { this.rmw(m, n, z, d => { const c = this.x, v = ((0 - d - c) & MASK[z]) >>> 0; this.c = this.x = d + c ? 1 : 0; this.v = (d & v) >>> TOP[z] & 1; this.n = v >>> TOP[z] & 1; if (v) this.z = 0; return v; }); return; }
        if (k === 2) { if (m === 0) this.setD(n, z, 0); else this.wr(this.addr(m, n, z), z, 0); this.n = this.v = this.c = 0; this.z = 1; return; }
        if (k === 4) { this.rmw(m, n, z, d => { const v = this.sub(d, 0, z); this.x = this.c; return v; }); return; }
        if (k === 6) { this.rmw(m, n, z, d => { const v = (~d & MASK[z]) >>> 0; this.logic(v, z); return v; }); return; }
        if (k === 10) { this.logic(this.get(m, n, z), z); return; } break; }
      case 5: {
        if (z === 3) { const c = this.cond(op >> 8 & 15); if (m === 1) { const d = S16(this.f16()); if (!c) { const v = (r[n] - 1) & 65535; this.setD(n, 1, v); if (v !== 65535) this.pc = at + 2 + d; } } else if (m === 0) this.setD(n, 0, c ? 255 : 0); else this.wr(this.addr(m, n, 0), 0, c ? 255 : 0); return; }
        const s = q || 8; if (m === 1) { r[8 + n] += op & 0x100 ? -s : s; return; }
        this.rmw(m, n, z, d => { const v = op & 0x100 ? this.sub(s, d, z) : this.add(s, d, z); this.x = this.c; return v; }); return; }
      case 6: { const c = op >> 8 & 15, d = op & 255 ? S8(op) : S16(this.b.r16(this.pc)), next = op & 255 ? this.pc : this.pc + 2; if (c === 1) { this.push(next); this.pc = at + 2 + d; } else this.pc = this.cond(c) ? at + 2 + d : next; return; }
      case 7: r[q] = S8(op); this.logic(r[q], 2); return;
      case 8: case 12:
        if (z === 3) { const s = this.get(m, n, 1), sg = op & 0x100;
          if (op >> 12 === 12) { r[q] = sg ? S16(r[q]) * S16(s) : (r[q] & 65535) * s; this.logic(r[q], 2); return; }
          if (!s) throw Error('division by zero at ' + at.toString(16)); const d = sg ? r[q] | 0 : r[q], e = sg ? S16(s) : s, w = Math.trunc(d / e); if (sg ? w !== S16(w) : w > 65535) { this.v = 1; return; } const rem = d - w * e; r[q] = (rem & 65535) << 16 | w & 65535; this.logic(w & 65535, 1); return; }
        if (op >> 12 === 12 && op & 0x100 && m < 2) { const a = z === 1 && m === 1 ? 8 + q : q, b = m === 1 ? 8 + n : n, t = r[a]; r[a] = r[b]; r[b] = t; return; }
        { const and = op >> 12 === 12, f = (a, b) => { const v = (and ? a & b : a | b) >>> 0; this.logic(v, z); return v; }; if (op & 0x100) this.rmw(m, n, z, d => f(d, (r[q] & MASK[z]) >>> 0)); else this.setD(q, z, f(this.get(m, n, z), (r[q] & MASK[z]) >>> 0)); return; }
      case 9: case 13: { const plus = op >> 12 === 13;
        if (z === 3) { const t = op & 0x100 ? 2 : 1, s = this.get(m, n, t), v = t === 1 ? S16(s) : s; r[8 + q] += plus ? v : -v; return; }
        const f = (s, d) => { const v = plus ? this.add(s, d, z) : this.sub(s, d, z); this.x = this.c; return v; };
        if (op & 0x100) { if (m < 2) throw Error('addx'); this.rmw(m, n, z, d => f((r[q] & MASK[z]) >>> 0, d)); } else this.setD(q, z, f(this.get(m, n, z), (r[q] & MASK[z]) >>> 0)); return; }
      case 11: {
        if (z === 3) { const t = op & 0x100 ? 2 : 1, s = this.get(m, n, t); this.sub(t === 1 ? S16(s) >>> 0 : s, r[8 + q], 2); return; }
        if (!(op & 0x100)) { this.sub(this.get(m, n, z), (r[q] & MASK[z]) >>> 0, z); return; }
        if (m === 1) { const s = this.rd(this.addr(3, n, z), z); this.sub(s, this.rd(this.addr(3, q, z), z), z); return; }
        this.rmw(m, n, z, d => { const v = (d ^ r[q] & MASK[z]) >>> 0; this.logic(v, z); return v; }); return; }
      case 14: {
        if (z === 3) { const a = this.addr(m, n, 1); this.wr(a, 1, this.shift(op >> 9 & 3, op & 0x100, 1, this.rd(a, 1), 1)); return; }
        this.setD(n, z, this.shift(op >> 3 & 3, op & 0x100, op & 0x20 ? r[q] & 63 : q || 8, r[n] & MASK[z], z)); return; }
    }
    throw Error('instruction ' + op.toString(16) + ' at ' + at.toString(16));
  }
}
class VDP {
  constructor(read) { this.read = read; this.vram = new Uint8Array(65536); this.cram = new Uint16Array(64); this.vsram = new Uint16Array(64); this.reg = new Uint8Array(32); this.a = this.code = 0; this.half = this.fill = false; }
  ctrl(v) {
    if (this.half) { this.half = false; this.a = this.a & 0x3FFF | (v & 3) << 14; this.code = this.code & 3 | v >> 2 & 0x3C; if (this.code & 32 && this.reg[1] & 16) this.dma(); return; }
    if ((v & 0xC000) === 0x8000) { this.reg[v >> 8 & 31] = v; return; }
    this.a = this.a & 0xC000 | v & 0x3FFF; this.code = this.code & 0x3C | v >> 14; this.half = true;
  }
  put(v) { const a = this.a; switch (this.code & 15) { case 1: this.vram[a & ~1] = a & 1 ? v : v >> 8; this.vram[a | 1] = a & 1 ? v >> 8 : v; break; case 3: this.cram[a >> 1 & 63] = v; break; case 5: this.vsram[a >> 1 & 63] = v; } this.a = a + this.reg[15] & 65535; }
  data(v) { this.half = false; if (this.fill) { this.fill = false; this.put(v); let n = (this.reg[19] | this.reg[20] << 8) || 65536; while (n--) { this.vram[this.a ^ 1] = v >> 8; this.a = this.a + this.reg[15] & 65535; } return; } this.put(v); }
  dma() { const R = this.reg, t = R[23] >> 6; let n = (R[19] | R[20] << 8) || 65536;
    if (t === 2) { this.fill = true; return; }
    if (t === 3) { let s = R[21] | R[22] << 8; while (n--) { this.vram[this.a] = this.vram[s]; s = s + 1 & 65535; this.a = this.a + R[15] & 65535; } return; }
    let s = (R[21] | R[22] << 8 | (R[23] & 127) << 16) * 2; while (n--) { this.put(this.read(s)); s += 2; } }
  /* image of 320 × 224, one 32-bit colour per dot */
  draw(out) {
    const { reg: R, vram: V } = this, w16 = a => V[a & 65535] << 8 | V[a + 1 & 65535], W = 320, pal = new Uint32Array(64), lv = [0, 52, 87, 116, 144, 172, 206, 255];
    for (let i = 0; i < 64; i++) { const c = this.cram[i]; pal[i] = 0xFF000000 | lv[c >> 9 & 7] << 16 | lv[c >> 5 & 7] << 8 | lv[c >> 1 & 7]; }
    if (!(R[1] & 64)) { out.fill(pal[R[7] & 63]); return; }
    const cw = [32, 64, 64, 128][R[16] & 3], ch = [32, 64, 64, 128][R[16] >> 4 & 3], hs = (R[13] & 63) << 10, A = (R[2] & 0x38) << 10, B = (R[4] & 7) << 13, WN = (R[3] & 0x3C) << 10, line = new Uint8Array(W), top = new Uint8Array(W), spr = new Uint8Array(W);
    const sat = (R[5] & 0x7E) << 9, S = []; for (let i = 0, k = 0; i < 80; i++) { const p = sat + 8 * k; S.push({ y: (w16(p) & 511) - 128, h: (V[p + 2] & 3) + 1, w: (V[p + 2] >> 2 & 3) + 1, t: w16(p + 4), x: (w16(p + 6) & 511) - 128, raw: w16(p + 6) & 511 }); k = V[p + 3] & 127; if (!k) break; }
    const layer = (base, y, scroll, vs, win) => { const wy = R[18] & 31, wx = (R[17] & 31) * 16;
      for (let x = 0; x < W; x++) {
        let X, Y, nt = base, cols = cw, rows = ch; const inW = win && ((R[18] & 128 ? y >> 3 >= wy : y >> 3 < wy) || (R[17] & 128 ? x >= wx : x < wx));
        if (inW) { X = x; Y = y; nt = WN; cols = 64; rows = 32; } else { X = x - scroll & cw * 8 - 1; Y = y + (R[11] & 4 ? this.vsram[(x >> 4) * 2 + (win ? 0 : 1)] : vs) & ch * 8 - 1; }
        const t = w16(nt + ((Y >> 3) * cols + (X >> 3)) * 2), fx = t & 0x800 ? 7 - (X & 7) : X & 7, fy = t & 0x1000 ? 7 - (Y & 7) : Y & 7, b = V[(t & 2047) * 32 + fy * 4 + (fx >> 1)], c = fx & 1 ? b & 15 : b >> 4;
        if (c && (t & 0x8000 || !top[x])) { line[x] = (t >> 13 & 3) << 4 | c; if (t & 0x8000) top[x] = 1; } } };
    for (let y = 0; y < 224; y++) {
      line.fill(R[7] & 63); top.fill(0); const k = R[11] & 3, o = hs + (k === 3 ? y * 4 : k === 2 ? (y >> 3) * 32 : 0);
      layer(B, y, w16(o + 2) & 1023, this.vsram[1] & 1023, false); layer(A, y, w16(o) & 1023, this.vsram[0] & 1023, true);
      spr.fill(0); let dots = 0, num = 0, masked = false;
      for (const s of S) { if (y < s.y || y >= s.y + s.h * 8) continue; if (++num > 20) break; if (s.raw === 0 && num > 1) masked = true; dots += s.w * 8; if (dots > 320) break; if (masked) continue;
        let dy = y - s.y; if (s.t & 0x1000) dy = s.h * 8 - 1 - dy;
        for (let i = 0; i < s.w * 8; i++) { const x = s.x + i; if (x < 0 || x >= W || spr[x]) continue; const dx = s.t & 0x800 ? s.w * 8 - 1 - i : i, t = (s.t & 2047) + (dx >> 3) * s.h + (dy >> 3), b = V[(t * 32 + (dy & 7) * 4 + (dx & 7) / 2 | 0) & 65535], c = dx & 1 ? b & 15 : b >> 4;
          if (c) { spr[x] = 1; if (s.t & 0x8000 || !top[x]) line[x] = (s.t >> 13 & 3) << 4 | c; } } }
      for (let x = 0, p = y * W; x < W; x++) out[p + x] = pal[line[x]];
    } }
}
/* The console and what it takes to make it play a scene. `rom`: the cartridge. */
class Console {
  constructor(rom) { this.rom = rom; this.ram = new Uint8Array(65536); this.sounds = []; this.frame = 0; this.half = null;
    const ram = this.ram, me = this, r8 = a => (a &= 0xFFFFFF, a >= 0xE00000 ? ram[a & 65535] : a < 0x100000 ? rom[a] : a === 0xC00004 ? 0x36 : 0), r16 = a => { a &= 0xFFFFFF; if (a >= 0xE00000) { a &= 65535; return ram[a] << 8 | ram[a + 1 & 65535]; } return a < 0x100000 ? rom[a] << 8 | rom[a + 1] : a >> 16 === 0xC0 && a & 4 ? 0x3600 : 0; };
    this.vdp = new VDP(a => r16(a)); const io = (a, v) => { if (a >> 16 === 0xC0) a & 4 ? me.vdp.ctrl(v) : me.vdp.data(v); };
    this.cpu = new CPU({ r8, r16, w8(a, v) { a &= 0xFFFFFF; if (a >= 0xE00000) ram[a & 65535] = v; else if (a === 0xA01C0A) me.sounds.push([me.frame, v]); else io(a, v << 8 | v); }, w16(a, v) { a &= 0xFFFFFF; if (a >= 0xE00000) { a &= 65535; ram[a] = v >> 8; ram[a + 1 & 65535] = v; } else io(a, v); } }); this.cpu.r[15] = 0xFFFFFF00; }
  poke(a, ...v) { v.forEach((x, i) => this.ram[a + i & 65535] = x); }
  poke4(a, v) { this.poke(a, v >>> 24, v >> 16, v >> 8, v); }
  call(pc, regs = {}, limit = 2e8) { const c = this.cpu; for (const k in regs) c.r[+k[1] + (k[0] === 'a' ? 8 : 0)] = regs[k]; c.push(0xFFFFFE); c.pc = pc; while (c.pc !== 0xFFFFFE && limit--) { if (c.pc === 0x5AD2) { this.blank(); c.step(); } c.step(); } }
  /* the display interrupt: the game sends its sprites, palettes and planes there */
  blank() { const c = this.cpu, back = c.pc; c.push(back); c.r[15] -= 2; c.wr(c.r[15], 1, 0x2300 | c.ccr); c.pc = 0x518C; const level = c.r[15] + 6 >>> 0; let n = 4e6; while (!(c.pc === back && c.r[15] === level) && n--) c.step(); this.frame++; }
  /* advances by one frame; returns false when the program reaches one of the stops */
  next(stops, hooks = {}) { const c = this.cpu; let n = 6e7; if (c.pc === 0x5AD2) { this.blank(); c.step(); c.step(); } while (n--) { if (stops.includes(c.pc)) return false; hooks[c.pc]?.(c, this); if (c.pc === 0x5AD2) return true; c.step(); } throw Error('endless scene'); }
}
/* Sets up a combat or a bombing, then lets the game run.
   o: { a, wa, na, ea, ga } attacker, weapon, strength, experience, cell; { t, wt, nt, et, gt } target; sky, soil, dist, bomb, seed */
const END = 0x15404, U = 0xB000, UNITS = 0x2B1F2, ARMS = 0x30D96;
function stage(rom, o) {
  const k = new Console(rom), w = a => rom[a] << 8 | rom[a + 1], f = i => UNITS + 34 * i, arm = (i, j) => ARMS + 14 * w(f(i) + 26 + 2 * j), dist = o.dist > 1 ? o.dist : 1, x = 30, y = 30;
  k.poke4(0x20, o.seed || 0x2A6D365A); k.call(0x4FC0); k.vdp.vsram[1] = 0x100; k.poke(0xCD06, 12, 13); k.call(0x81FE);
  for (let c = 0; c < 8; c++) { k.poke(0xC809 + 32 * c, c ? 2 : 1); k.poke(0xC80B + 32 * c, 1 << c); k.poke4(0xC804 + 32 * c, 0xFFFFB000 + 768 * c); k.poke(0xC808 + 32 * c, 32); }
  k.ram.fill(255, U, U + 6144); k.ram.fill(1, 0xA000, 0xB000); k.ram.fill(100, 0xC900, 0xCA00); k.poke(0xA000 + 64 * y + x, o.ga); k.poke(0xA000 + 64 * y + x + dist, o.gt); k.poke4(0xCC10, 0xFFFFC800); k.poke(0xCC20, 0, 0, 64, 64); k.poke(0xCDAA, o.sky || 0); k.poke(0xCDAB, o.soil || 0);
  const put = (at, X, i, n, e, side) => k.poke(at, y, X, i >> 8, i, n, rom[f(i) + 12], ...[0, 1, 2, 3].map(j => rom[arm(i, j) + 10]), 255, 255, 255, 255, e, side, 0, 0); const B = U + 768 * 6;
  put(U, x, o.a, o.na, o.ea || 0, 0); if (!o.bomb) put(B, x + dist, o.t, o.nt, o.et || 0, 6);
  k.poke4(0xCD0C, 0xFFFF0000 + U); k.poke4(0xCD10, f(o.a)); k.poke4(0xCD42, 0xFFFF0000 + B); k.poke4(0xCD8A, f(o.t || 0)); k.poke4(0xCD82, arm(o.a, o.wa)); k.poke(0xCD86, 0, o.wa); k.poke(0xCDA0, 1);
  const c = k.cpu; c.r[15] = 0xFFFFFE00; c.push(END); let hooks = {}, shot = 0;
  if (o.bomb) {
    k.ram[0xA000 + 64 * y + x + (dist > 1 ? dist : 0)] = o.gt;
    if (dist > 1) { k.poke(0xCD48, 4); k.poke(0xCD20, x + dist - 3, y - 2); k.poke(0xCD1E, 3, 2); k.poke(0x7000 + 64 * y + x + dist, 64); c.pc = 0xAEB4; k.poke(0xCDC5, 1); c.r[8] = 0xFFFFA000 + 64 * y + x + dist; c.pc = 0xAEB8; }
    else { c.r[0] = o.wa; c.pc = 0xAE84; }
  } else { c.pc = 0xD73C; k.poke(0xCDC5, dist > 1 ? 1 : 0);
    if (o.wt !== 'auto' && o.wt !== undefined) hooks[0xD842] = q => { if (!shot++) { q.r[10] = arm(o.t, +o.wt); q.r[1] = q.r[1] & ~255 | 1; q.r[0] = +o.wt; } }; }
  return { k, from: k.frame, next: () => k.next([END, 0xDB46, 0xF5AA], hooks), draw: out => k.vdp.draw(out), get result() { return o.bomb ? { hp: k.ram[0xC900] } : { a: k.ram[0xD066], t: k.ram[0xD086], first: Math.sign(k.ram[0xD067] - k.ram[0xD087]) }; } };
}
root.CONSOLE = { CPU, VDP, Console, stage };
if (typeof module !== 'undefined') module.exports = root.CONSOLE;
})(typeof window === 'undefined' ? globalThis : window);
