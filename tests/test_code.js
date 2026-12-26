/* Traces the program the way the explorer does and writes every instruction: node tests/test_code.js ROM OUTPUT.json */
const fs = require('fs'), path = require('path'), E = path.join(__dirname, '../explorer/');
const M68K = require(E + 'm68k.js'), AD_CODE = require(E + 'code.js'), d = fs.readFileSync(process.argv[2]);
const src = fs.readFileSync(E + 'index.html', 'utf8'), a = src.indexOf('let CODE;'), b = src.indexOf('/* what an address refers to */');
const P = new Function('g', 'M68K', 'AD_CODE', src.slice(a, b) + 'return program();')({ d }, M68K, AD_CODE);
const bad = [];
P.zones.forEach((z, i) => { if (z.end <= z.a) bad.push('zone ' + z.a.toString(16)); if (z.f === 'empty' && d.subarray(z.a, z.end).some(x => x !== 255)) bad.push('not empty ' + z.a.toString(16)); });
for (const v of P.ins.values()) if (!['prog', 'modem'].includes(P.zone(v.a).f)) bad.push('code outside the program ' + v.a.toString(16));
for (const [x] of AD_CODE.ROUTINES) if (!P.R.has(parseInt(x, 16))) bad.push('name without routine ' + x);
fs.writeFileSync(process.argv[3], JSON.stringify([...P.ins.values()].map(v => [v.a, v.k, v.t])));
console.log(P.zones.length, 'zones,', P.R.size, 'entries,', P.ins.size, 'instructions,', P.bytes, 'bytes; errors:', bad.length, bad.slice(0, 5));
process.exitCode = bad.length ? 1 : 0;
