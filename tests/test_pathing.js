/* Compares our movements with the game's: node tests/test_pathing.js ROM build/pathing.json */
const fs = require('fs'), { AD } = require('../explorer/rom.js');
const g = AD.open(new Uint8Array(fs.readFileSync(process.argv[2]))), ref = JSON.parse(fs.readFileSync(process.argv[3])), raw = s => new Uint8Array(Buffer.from(s, 'base64'));
let cells = 0, dist = 0, flag = 0, trips = 0, bad = 0, traps = 0, shown = 0;
ref.forEach((c, n) => {
  const units = c.units.map(e => ({ ...e, t: g.units[e.t] })), r = g.reach({ map: raw(c.map), ground: c.ground, sky: c.sky, mask: c.mask, units, me: 0, budget: c.budget }), D = raw(c.dist), F = raw(c.flag);
  for (let i = 0; i < 4096; i++) { cells += D[i] < 255; if (D[i] !== r.dist[i]) { dist++; if (shown++ < 6) console.log('distance', n, i >> 6, i & 63, D[i], r.dist[i]); } if (F[i] !== r.flag[i]) { flag++; if (shown++ < 12) console.log('flag', n, i >> 6, i & 63, F[i].toString(2), r.flag[i].toString(2)); } }
  for (const t of c.trips) { trips++; const q = g.route(r, t[0]), fuel = Math.max(0, c.fuel - r.dist[q.end]); traps += q.trap || q.hit; const ok = t[1] < 0 ? q.hit : t[1] === q.end && t[2] === fuel && !q.hit && !!t[3] === q.trap; if (!ok) { bad++; if (shown++ < 20) console.log('trip', n, t, q, fuel); } }
});
console.log(`${ref.length} units, ${cells} cells reached; wrong distances: ${dist}, wrong flags: ${flag}; ${trips} trips, ${traps} of them interrupted, mismatches: ${bad}`); process.exitCode = +!!(dist || flag || bad);
