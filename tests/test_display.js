/* Replays a scene in the page's console; writes the starting memory and every frame, in levels 0-7. Run by test_display.py. */
const fs = require('fs'), { stage } = require('../explorer/console.js'), [, , rom, order, dir] = process.argv;
JSON.parse(order).forEach((o, i) => { const s = stage(new Uint8Array(fs.readFileSync(rom)), o), px = new Uint32Array(71680), out = [], lv = {}; [0, 52, 87, 116, 144, 172, 206, 255].forEach((v, k) => lv[v] = k);
  fs.writeFileSync(`${dir}/${i}.ram`, s.k.ram); fs.writeFileSync(`${dir}/${i}.reg`, JSON.stringify([s.k.cpu.pc, ...s.k.cpu.r]));
  while (s.next()) { s.draw(px); out.push(Buffer.from(Uint16Array.from(px, p => lv[p & 255] << 6 | lv[p >> 8 & 255] << 3 | lv[p >> 16 & 255]).buffer)); }
  fs.writeFileSync(`${dir}/${i}.img`, Buffer.concat(out)); fs.writeFileSync(`${dir}/${i}.res`, JSON.stringify(s.result)); });
