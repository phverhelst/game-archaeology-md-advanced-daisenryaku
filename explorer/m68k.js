/* 68000 disassembler. dis(d, a) returns [length, text, target if any]. Same notation as Musashi, compared by tests/test_code.js. */
(function (root) {
'use strict';
const X = (n, s) => '$' + (n >>> 0).toString(16) + (s || ''), SX = (v, bits) => { const m = 2 ** bits, x = v >= m / 2 ? v - m : v; return (x < 0 ? '-$' : '$') + Math.abs(x).toString(16); };
const CC = 't f hi ls cc cs ne eq vc vs pl mi ge lt gt le'.split(' '), SZ = ['b', 'w', 'l'];
function dis(d, at) {
  let p = at, to = null, note = ''; const w = () => { const v = d[p] << 8 | d[p + 1]; p += 2; return v; }, l = () => w() * 65536 + w();
  const op = w(), hi = op >> 12, r9 = op >> 9 & 7, m = op >> 3 & 7, r = op & 7, s8 = op >> 6 & 3, opm = op >> 6 & 7;
  const idx = (base, b) => { const e = w(); return `(${e & 255 ? SX(e & 255, 8) + ',' : ''}${base},${e & 0x8000 ? 'A' : 'D'}${e >> 12 & 7}.${e & 0x800 ? 'l' : 'w'})`; };
  const imm = s => s === 0 ? '#' + SX(w() & 255, 8) : s === 1 ? '#' + SX(w(), 16) : '#' + SX(l(), 32);
  const uimm = s => '#' + X(s === 0 ? w() & 255 : s === 1 ? w() : l());
  const ea = (m, r, s) => {
    switch (m) {
      case 0: return 'D' + r; case 1: return 'A' + r; case 2: return `(A${r})`; case 3: return `(A${r})+`; case 4: return `-(A${r})`;
      case 5: return `(${SX(w(), 16)},A${r})`; case 6: return idx('A' + r);
    }
    if (r === 0) { const v = w(); return X(v) + '.w'; } if (r === 1) { const v = l(); to = v; return X(v) + '.l'; }
    if (r === 2) { const b = p, v = w(); to = b + (v << 16 >> 16) & 0xFFFFFFFF; note = `; (${X(to)})`; return `(${SX(v, 16)},PC)`; }
    if (r === 3) return idx('PC'); if (r === 4) return s === 3 ? uimm(1) : imm(s); throw 0;
  };
  const E = s => ea(m, r, s), D = 'D' + r9, A = 'A' + r9; let t;
  const ok = (...ms) => { if (!ms.includes(m === 7 ? 7 + r : m)) throw 0; };
  const DATA = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], ALT = [0, 2, 3, 4, 5, 6, 7, 8], CTL = [2, 5, 6, 7, 8, 9, 10];
  const list = (v, rev) => { const o = []; for (const [n, k] of [['D', 0], ['A', 8]]) for (let i = 0; i < 8; i++) { const on = j => j < 8 && (v >> (rev ? 15 - k - j : k + j) & 1); if (on(i)) { let j = i; while (on(j + 1)) j++; o.push(n + i + (j > i ? `-${n}${j}` : '')); i = j; } } return o.join('/'); };
  try {
    if (hi === 0) {
      if (op & 0x100) {
        if (m === 1) { const v = w(), a = `(${SX(v, 16)},A${r})`; t = opm < 6 ? `movep.${opm & 1 ? 'l' : 'w'} ${a}, ${D}` : `movep.${opm & 1 ? 'l' : 'w'} ${D}, ${a}`; }
        else { ok(...(s8 ? ALT : [...DATA])); t = `${['btst', 'bchg', 'bclr', 'bset'][s8]} ${D}, ${E(0)}`; }
      } else if (r9 === 4) { const n = w() & 255; ok(...(s8 ? ALT : DATA.slice(0, 10))); t = `${['btst', 'bchg', 'bclr', 'bset'][s8]} #${X(n)}, ${E(0)}`; }
      else { const n = ['ori', 'andi', 'subi', 'addi', , 'eori', 'cmpi'][r9]; if (!n || s8 === 3) throw 0;
        if (m === 7 && r === 4 && [0, 1, 5].includes(r9) && s8 < 2) t = s8 ? `${n} ${uimm(1)}, SR` : `${n} ${uimm(0)}, CCR`;
        else { ok(...ALT); const u = [0, 1, 5].includes(r9); const i = u ? uimm(s8) : imm(s8); t = `${n}.${SZ[s8]} ${i}, ${E(s8)}`; } }
    } else if (hi < 4) {
      const s = [, 0, 2, 1][hi], src = m === 7 && r === 4 && (op >> 6 & 7) !== 1 ? uimm(s) : E(s), dm = op >> 6 & 7, k = to; if (dm === 1) { if (!s) throw 0; t = `movea.${SZ[s]} ${src}, ${A}`; } else { if (dm === 7 && r9 > 1) throw 0; const n = note; t = `move.${SZ[s]} ${src}, ${ea(dm, r9, s)}`; note = n; if (k !== null) to = k; }
    } else if (hi === 4) {
      if (op === 0x4AFC) throw 0;
      if (op >= 0x4E70 && op <= 0x4E77) { t = ['reset', 'nop', 'stop', 'rte', 'rtd', 'rts', 'trapv', 'rtr'][r]; if (r === 2) t += ' ' + uimm(1); if (r === 4) throw 0; }
      else if ((op & 0xFFF0) === 0x4E40) t = `trap #${X(op & 15)}`; else if ((op & 0xFFF8) === 0x4E50) t = `link A${r}, #${SX(w(), 16)}`; else if ((op & 0xFFF8) === 0x4E58) t = `unlk A${r}`;
      else if ((op & 0xFFF8) === 0x4E60) t = `move A${r}, USP`; else if ((op & 0xFFF8) === 0x4E68) t = `move USP, A${r}`;
      else if ((op & 0xFFC0) === 0x4E80) { ok(...CTL); t = `jsr ${E(2)}`; } else if ((op & 0xFFC0) === 0x4EC0) { ok(...CTL); t = `jmp ${E(2)}`; }
      else if (opm === 7) { ok(...CTL); t = `lea ${E(2)}, ${A}`; } else if (opm === 6) { ok(...DATA); t = `chk.w ${E(1)}, ${D}`; } else if (op & 0x100) throw 0;
      else if (r9 === 0) { ok(...ALT); t = s8 === 3 ? `move SR, ${E(1)}` : `negx.${SZ[s8]} ${E(s8)}`; } else if (r9 === 1) { if (s8 === 3) throw 0; ok(...ALT); t = `clr.${SZ[s8]} ${E(s8)}`; }
      else if (r9 === 2) { if (s8 === 3) { ok(...DATA); t = `move ${E(3)}, CCR`; } else { ok(...ALT); t = `neg.${SZ[s8]} ${E(s8)}`; } }
      else if (r9 === 3) { if (s8 === 3) { ok(...DATA); t = `move ${E(3)}, SR`; } else { ok(...ALT); t = `not.${SZ[s8]} ${E(s8)}`; } }
      else if (r9 === 4) {
        if (s8 === 0) { ok(...ALT); t = `nbcd ${E(0)}`; } else if (s8 === 1) { if (m === 0) t = `swap D${r}`; else { ok(...CTL); t = `pea ${E(2)}`; } }
        else if (m === 0) t = `ext.${s8 === 2 ? 'w' : 'l'} D${r}`; else { const v = w(); ok(2, 4, 5, 6, 7, 8); t = `movem.${s8 === 2 ? 'w' : 'l'} ${list(v, m === 4)}, ${E(2)}`; }
      } else if (r9 === 5) { ok(...ALT); t = s8 === 3 ? `tas ${E(0)}` : `tst.${SZ[s8]} ${E(s8)}`; }
      else if (r9 === 6 && s8 > 1) { const v = w(); ok(2, 3, 5, 6, 7, 8, 9, 10); t = `movem.${s8 === 2 ? 'w' : 'l'} ${E(2)}, ${list(v)}`; } else throw 0;
    } else if (hi === 5) {
      if (s8 === 3) { const c = CC[op >> 8 & 15]; if (m === 1) { const b = p; to = b + (w() << 16 >> 16); t = `db${op >> 8 & 15 ? (c === 'f' ? 'ra' : c) : 't'} D${r}, ${X(to)}`; } else { ok(...ALT); t = `s${c} ${E(0)}`; } }
      else { if (m === 7 && r > 1) throw 0; if (m === 1 && !s8) throw 0; t = `${op & 0x100 ? 'subq' : 'addq'}.${SZ[s8]} #${r9 || 8}, ${E(s8)}`; }
    } else if (hi === 6) { const b = p, c = op >> 8 & 15; let v = op & 255; v = v ? v << 24 >> 24 : w() << 16 >> 16; to = b + v; t = `${c === 0 ? 'bra' : c === 1 ? 'bsr' : 'b' + CC[c]} ${X(to)}`; }
    else if (hi === 7) { if (op & 0x100) throw 0; t = `moveq #${SX(op & 255, 8)}, ${D}`; }
    else if (hi === 0xE) {
      const n = ['as', 'ls', 'rox', 'ro']; if (s8 === 3) { if (op & 0x800) throw 0; ok(...ALT.slice(1)); t = `${n[r9 & 3]}${op & 0x100 ? 'l' : 'r'}.w ${E(1)}`; }
      else t = `${n[op >> 3 & 3]}${op & 0x100 ? 'l' : 'r'}.${SZ[s8]} ${op & 0x20 ? D : '#' + (r9 || 8)}, D${r}`;
    } else if (hi === 0xA || hi === 0xF) throw 0;
    else {
      const n = { 8: 'or', 9: 'sub', 0xB: 'cmp', 0xC: 'and', 0xD: 'add' }[hi];
      if (s8 === 3) { if (hi === 8) { ok(...DATA); t = `${op & 0x100 ? 'divs' : 'divu'}.w ${E(1)}, ${D}`; } else if (hi === 0xC) { ok(...DATA); t = `${op & 0x100 ? 'muls' : 'mulu'}.w ${E(1)}, ${D}`; } else { const s = op & 0x100 ? 2 : 1; t = `${n}a.${SZ[s]} ${m === 7 && r === 4 ? uimm(s) : E(s)}, ${A}`; } }
      else if (!(op & 0x100)) { if (m === 1 && (!s8 || hi === 8 || hi === 0xC)) throw 0; t = `${n}.${SZ[s8]} ${E(s8)}, ${D}`; }
      else if (hi === 0xB) { if (m === 1) t = `cmpm.${SZ[s8]} (A${r})+, (A${r9})+`; else { ok(...ALT); t = `eor.${SZ[s8]} ${D}, ${E(s8)}`; } }
      else if (m < 2) {
        const q = m ? `-(A${r}), -(A${r9})` : `D${r}, ${D}`;
        if (hi === 9 || hi === 0xD) t = `${n}x.${SZ[s8]} ${q}`; else if (s8 === 0) t = `${hi === 8 ? 'sbcd' : 'abcd'} ${q}`;
        else if (hi === 0xC && s8 === 1) t = m ? `exg A${r9}, A${r}` : `exg ${D}, D${r}`; else if (hi === 0xC && s8 === 2 && m) t = `exg ${D}, A${r}`; else throw 0;
      } else { ok(...ALT.slice(1)); t = `${n}.${SZ[s8]} ${D}, ${E(s8)}`; }
    }
  } catch (e) { if (e !== 0) throw e; return [2, `dc.w ${X(op)}`, null]; }
  return [p - at, t + note, to];
}
root.M68K = { dis };
if (typeof module !== 'undefined') module.exports = root.M68K;
})(typeof window === 'undefined' ? globalThis : window);
