/* Our YM2612 against that of Genesis Plus GX, sample by sample.
   node tests/test_fm_chip.js ROM write; python3 tests/test_fm_chip.py; node tests/test_fm_chip.js ROM compare */
const fs = require('fs'), path = require('path'), S = require('../explorer/sound.js'), B = path.join(__dirname, '..', 'build'), rom = new Uint8Array(fs.readFileSync(process.argv[2])), ids = process.argv[4] ? process.argv[4].split(',').map(x => parseInt(x, 16)) : [...Array(10).keys()].map(i => 0x81 + i).concat([...Array(39).keys()].map(i => 0x90 + i)), SEC = +(process.argv[5] || 12);
const mute = JSON.parse(process.env.MUTE || '[]');
const play = id => { const m = new S.Machine(rom); m.log = []; const n = Math.floor(S.RATE * (id < 0x90 ? SEC : 3)), L = new Int32Array(n), R = new Int32Array(n); mute.forEach(k => m.ym.mute[k] = 1); for (let i = 0; i < n; i++) { if (i === 5000) m.send(id); m.tick(); L[i] = m.ym.left; R[i] = m.ym.right; } return { id, n, L, R, log: m.log.filter(x => x[1] < 4) }; };
if (process.argv[3] === 'write') fs.writeFileSync(path.join(B, 'fm.json'), JSON.stringify(ids.map(play).map(({ id, n, log }) => ({ id, n, log }))));
else {
  const raw = fs.readFileSync(path.join(B, 'fm.raw')), ref = new Int32Array(raw.buffer, raw.byteOffset, raw.length >> 2); let at = 0, low = 1, same = 0, all = 0;
  for (const id of ids) {
    const p = play(id); let best = [-2, 0]; for (const d of [-1, 0, 1]) { let u = 0, v = 0, w = 0; for (let i = 1; i < p.n - 1; i++) { const a = p.L[i], b = ref[at + 2 * (i + d)]; u += a * b; v += a * a; w += b * b; } const c = v && w ? u / Math.sqrt(v * w) : v === w ? 1 : 0; if (c > best[0]) best = [c, d, Math.sqrt(w / v)]; }
    let first = -1, eq = 0; for (let i = 1; i < p.n - 1; i++) if (p.L[i] === ref[at + 2 * (i + best[1])] && p.R[i] === ref[at + 2 * (i + best[1]) + 1]) eq++; else if (first < 0) first = i;
    at += 2 * p.n; low = Math.min(low, best[0]); same += eq; all += p.n; if (process.env.V || best[0] < .999) console.log(id.toString(16), 'correlation', best[0].toFixed(5), 'shift', best[1], 'ratio', best[2]?.toFixed(3), 'identical', (100 * eq / p.n).toFixed(1) + '%', 'first mismatch', first, first > 0 ? [p.L[first], ref[at - 2 * p.n + 2 * (first + best[1])]] : '');
  }
  console.log(`${ids.length} sounds; lowest correlation ${low.toFixed(5)}; identical samples ${(100 * same / all).toFixed(2)}%`);
}
