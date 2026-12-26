/* Does our driver (explorer/sound.js) write the same thing to the chips as the game, and does it sound alike? node tests/test_sound.js ROM build/sound.json build/sound.raw */
const fs = require('fs'), S = require('../explorer/sound.js'), rom = new Uint8Array(fs.readFileSync(process.argv[2])), ref = JSON.parse(fs.readFileSync(process.argv[3])), raw = fs.readFileSync(process.argv[4]);
const pcm = new Int16Array(raw.buffer, raw.byteOffset, raw.length >> 1), rate = ref.rate.find(x => x > 20000);
/* one line per order: register and value; without the clock settings, which the driver repeats in a loop */
const orders = l => { const o = [], ad = [0, 0]; for (const [p, v] of l) { if (p === 4) o.push('p' + v); else if (!(p & 1)) ad[p >> 1] = v; else { const r = ad[p >> 1]; if (p === 1 && r >= 0x24 && r <= 0x27) continue; o.push((p >> 1) * 256 + r + ':' + v); } } return o; };
let bad = 0, total = 0, worst = 1;
for (const s of ref.sounds) {
  const m = new S.Machine(rom); for (let i = 0; i < S.RATE / 4; i++) m.tick(); m.log = []; m.send(s.id);
  const secs = s.len / rate, N = Math.floor(secs * S.RATE), L = new Float32Array(N), R = new Float32Array(N); m.render(L, R);
  const a = orders(s.port.map((p, i) => [p, s.val[i]])), b = orders(m.log.map(x => [x[1], x[2]])), n = Math.min(a.length, b.length); let k = 0; while (k < n && a[k] === b[k]) k++; total += k;
  /* volume envelope, per twentieth of a second */
  const W = 0.05, env = (f, sr, len) => { const e = []; for (let t = 0; t + W < len / sr; t += W) { let q = 0, c = 0; for (let i = Math.floor(t * sr); i < (t + W) * sr; i++) { const v = f(i); q += v * v; c++; } e.push(Math.sqrt(q / c)); } return e; };
  const mean = x => x.reduce((p, q) => p + q, 0) / x.length, A = env(i => pcm[2 * (s.at + i)] / 32768, rate, s.len), ma = mean(A); let c = -1, mb = 0;
  for (const lag of [-900, 0, 900, 1800]) { const B = env(i => L[i - lag] ?? 0, S.RATE, N); mb = mean(B); let u = 0, v = 0, w = 0; A.forEach((x, i) => { const y = B[i] ?? 0; u += (x - ma) * (y - mb); v += (x - ma) ** 2; w += (y - mb) ** 2; }); c = Math.max(c, v && w ? u / Math.sqrt(v * w) : 1); }
if (ma > .001) worst = Math.min(worst, c); const ok = k === n && Math.abs(a.length - b.length) < 60; bad += !ok;
  if (!ok || process.argv[5]) console.log(s.id.toString(16), 'orders', a.length, b.length, ok ? 'identical' : `mismatch at order ${k}: ${a.slice(k, k + 5)} / ${b.slice(k, k + 5)}`, 'volume', ma.toFixed(4), mb.toFixed(4), 'correlation', c.toFixed(3));
}
console.log(`${ref.sounds.length} sounds, ${total} identical orders, different sounds: ${bad}; envelope: lowest correlation ${worst.toFixed(3)}`); process.exitCode = +!!bad;
