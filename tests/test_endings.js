/* The two endings: the credits transcribed in story.js, letter by letter against the ROM. With FOLDER (written by tests/test_endings.py), the photos too, dot by dot.
   Usage: node tests/test_endings.js ROM [FOLDER] */
const fs = require('fs'), { AD } = require('../explorer/rom.js'); globalThis.AD = AD;
const S = require('../explorer/story.js').STORY ?? globalThis.STORY, g = AD.open(new Uint8Array(fs.readFileSync(process.argv[2]))), bare = s => s.replace(/[\s|·]/g, ''); let bad = 0;
g.credits().forEach((c, i) => { if (bare(S.CREDITS[i]) !== c) { bad++; console.log('card', i, bare(S.CREDITS[i]), c); } });
if (S.CREDITS.length !== 18 || S.DATES.length !== 10) bad++;
const D = process.argv[3];
if (D) [[g.ending(0).photo, 'ending0'], [g.ending(1).photo, 'ending1'], [g.portrait(), 'portrait']].forEach(([p, n]) => {
  const im = JSON.parse(fs.readFileSync(`${D}/${n}.json`)), pt = i => { const c = p.pal[p.px[i]]; return p.px[i] ? [c >> 1 & 7, c >> 5 & 7, c >> 9 & 7].join() : null; };
  let best = 1e9; for (let oy = 0; oy + p.h <= 224; oy += 8) for (let ox = 0; ox + p.w <= 320; ox += 8) { let e = 0; for (let y = 0; y < p.h && e < best; y += 1) for (let x = 0; x < p.w; x++) { const q = pt(y * p.w + x); if (q && q !== im[(oy + y) * 320 + ox + x]) e++; } best = Math.min(best, e); }
  console.log(n, 'different dots:', best); bad += best > 0; });
console.log('credits:', S.CREDITS.length, 'cards; errors:', bad); process.exitCode = bad ? 1 : 0;
