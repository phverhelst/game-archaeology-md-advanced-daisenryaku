/* Compares maps, units, drawn cells and branches with the game's memory (reference: tests/reference_maps.py). */
const fs = require('fs'), { AD } = require('../explorer/rom.js');
const g = AD.open(new Uint8Array(fs.readFileSync(process.argv[2]))), ref = JSON.parse(fs.readFileSync(process.argv[3]));
let maps = 0, unitsOk = 0, units = 0, hexes = 0, hexOk = 0, overs = 0, go = 0, special = [], bad = [];
ref.forEach((r, i) => {
  const s = g.scenario(i), m = g.mapOf(s), M = Buffer.from(r.map, 'hex'), U = Buffer.from(r.units, 'hex'), A = Buffer.from(r.pa, 'hex'), B = Buffer.from(r.pb, 'hex'), W = Buffer.from(r.armies, 'hex');
  /* the game then marks the cells outside the bounds (bit 7, or $A2 above and below) */
  let ok = true; for (let y = s.y0; y < s.y1; y++) for (let x = s.x0; x < s.x1; x++) if ((M[y * 64 + x] ^ m[y * 64 + x]) & 127) ok = false; ok ? maps++ : bad.push('map ' + i);
  s.sides.forEach(c => c.units.forEach((u, k) => { units++; const p = (W[c.k * 32 + 6] << 8 | W[c.k * 32 + 7]) - 0xB000 + 24 * k; if (U[p] === u.y && U[p + 1] === u.x && (U[p + 2] << 8 | U[p + 3]) === u.type && U[p + 15] === c.k) unitsOk++; else if (bad.length < 9) bad.push(`unit ${i}/${c.k}/${k}`); }));
  for (let y = r.cy; y < r.cy + 9; y++) for (let x = r.cx; x < r.cx + 12; x++) {
    const h = g.hex(M, x, y, r.ground), row = (y % 12) * 256; let same = true, o = true;
    for (let k = 0; k < 6; k++) { const at = row + (k > 2 ? 128 : 0) + ((x * 6 + (k % 3) * 2) & 127); if (B.readUInt16BE(at) !== h.base[k]) same = false; if (h.over && (A.readUInt16BE(at) & 0x7fff) !== h.over[k]) o = false; }
    hexes++; const unit = [...Array(256).keys()].some(k => U[24 * k] === y && U[24 * k + 1] === x); if (h.over && !unit) overs++; if (same && (o || unit)) hexOk++; else if (bad.length < 9) bad.push(`cell ${i}: ${x},${y} ${same} ${o}`);
  }
  r.go.forEach((v, k) => { if (v === s.next[k].to) go++; else special.push([i, k, v]); });
});
console.log(`maps ${maps}/44, units ${unitsOk}/${units}, drawn cells ${hexOk}/${hexes} (${overs} of them with a bridge or port), branches ${go}/132, others: ${JSON.stringify(special)}`); if (bad.length) { console.log(bad); process.exitCode = 1; }
