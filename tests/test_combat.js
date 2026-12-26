/* Replays with explorer/rom.js the fights played by the game (tests/reference_combat.py), same random draws included. */
const fs = require('fs'), { AD } = require('../explorer/rom.js');
const g = AD.open(new Uint8Array(fs.readFileSync(process.argv[2]))), ref = JSON.parse(fs.readFileSync(process.argv[3]));
const count = { 'close range': 0, 'indirect fire': 0, 'scattered shots': 0 }; let bad = [], worst = 0;
ref.forEach((r, i) => {
  const o = { ...r, a: g.units[r.a], t: g.units[r.t] }, s = g.setup(o); let seed = r.seed;
  const rnd = () => { const d = Math.imul(seed || 0x2A6D365A, 41) >>> 0, lo = d & 0xffff; seed = (((d >>> 16) + lo & 0xffff) << 16 | lo) >>> 0; return lo; };   /* $5AF4 */
  const missed = s.far && (r.seed & 0xffff) % 100 >= s.aim;
  if (missed !== r.missed) return bad.push([i, 'scatter', s.aim]);
  if (missed) return count['scattered shots']++; count[s.far ? 'indirect fire' : 'close range']++;
  const f = g.fight(o, rnd), got = [f.la, f.lt, f.ea, f.et, s.A.hit, s.T.hit]; if (got.join() !== r.res.join()) bad.push([i, got.join(), r.res.join()]);
  const q = g.odds(o); worst = Math.max(worst, Math.abs(q.pa.reduce((x, y) => x + y) - 1), Math.abs(q.pt.reduce((x, y) => x + y) - 1));
});
/* the exact probabilities against 20,000 draws */
let gap = 0; for (const r of ref.filter(r => !r.missed).slice(0, 40)) { const o = { ...r, a: g.units[r.a], t: g.units[r.t] }, q = g.odds(o); let a = 0, t = 0; for (let k = 0; k < 20000; k++) { const f = g.fight(o, () => Math.random() * 65536 | 0); a += f.la; t += f.lt; } const m = p => p.reduce((x, v, k) => x + v * k, 0); gap = Math.max(gap, Math.abs(a / 20000 - m(q.pa)), Math.abs(t / 20000 - m(q.pt))); }
console.log(`${ref.length} fights:`, count, `mismatches: ${bad.length}; computed against drawn average: largest gap ${gap.toFixed(3)}`); if (bad.length || worst > 1e-9) { console.log(bad.slice(0, 8)); process.exitCode = 1; }
