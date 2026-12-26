/* Compares the decoded images with those the game builds (reference produced by tests/reference.py). */
const fs = require('fs'), { AD } = require('../explorer/rom.js');
const g = AD.open(new Uint8Array(fs.readFileSync(process.argv[2]))), ref = JSON.parse(fs.readFileSync(process.argv[3]));
let ok = 0, bad = [];
for (const [k, r] of Object.entries(ref)) {
  let same = false;
  try {
    const p = g.picture(parseInt(k, 16)), b = Buffer.from(r.px, 'hex'), pal = Buffer.from(r.pal, 'hex');
    same = p.w === r.w * 8 && p.h === r.h * 8 && p.pal.slice(2).every((c, i) => c === pal.readUInt16BE(4 + 2 * i));
    for (let y = 0; same && y < p.h; y++) for (let x = 0; x < p.w; x++) {
      const a = ((x >> 3) * r.h + (y >> 3)) * 32 + (y & 7) * 4 + ((x & 7) >> 1), c = x & 1 ? b[a] & 15 : b[a] >> 4;
      if (c !== p.px[y * p.w + x]) { same = false; break; }
    }
  } catch (e) { same = false; r.err = e.message; }
  same ? ok++ : bad.push([k, r.unit, r.err || '']);
}
console.log(`identical images: ${ok} out of ${Object.keys(ref).length}`); if (bad.length) { console.log(bad.slice(0, 12)); process.exitCode = 1; }
