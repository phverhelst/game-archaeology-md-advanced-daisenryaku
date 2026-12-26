/* The page's 68000 against the translated engine: same memory after a whole computer turn?
   Usage: node tests/test_console.js ROM before.bin after.bin (files written by tests/test_console.py) */
const fs = require('fs'), { Console } = require('../explorer/console.js'), rom = new Uint8Array(fs.readFileSync(process.argv[2])), a = fs.readFileSync(process.argv[3]), b = fs.readFileSync(process.argv[4]);
const k = new Console(rom), c = k.cpu; k.ram.set(a.subarray(0, 65536)); for (let i = 0; i < 16; i++) c.r[i] = a.readUInt32LE(65536 + 4 * i); c.pc = 0x867A; let n = 0; const t = Date.now();
while (c.pc !== 0x8680) { if (c.pc === 0x5AC6) c.pc = c.pop(); else c.step(); n++; }
let d = 0; for (let i = 0; i < 0xFD00; i++) d += k.ram[i] !== b[i]; for (let i = 0; i < 16; i++) d += c.r[i] !== b.readUInt32LE(65536 + 4 * i);
console.log(n, 'instructions in', Date.now() - t, 'ms; mismatches', d); process.exit(d ? 1 : 0);
