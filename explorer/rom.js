/* Reading the Advanced Daisenryaku cartridge (Mega Drive, 1991). No game data here: only addresses and formats. */
(function (root) {
'use strict';
const SHA1 = '842430c0465d810576e75851023929fec873580d';
const AT = { units: 0x2B1F2, nUnits: 690, unitSize: 34, weapons: 0x30D96, nWeapons: 880, weaponSize: 14,
  weaponNames: 0x33DB6, nWeaponNames: 159, terrainNames: 0x2AE76, terrainDef: 0x2B18E, nTerrains: 62,
  pictures: 0x890F4, palettes: 0x85800, tiles: 0x92B74, maps: 0xF14B0, sizes: 0xF0F6C,
  scenarios: 0x7EF28, nScenarios: 44, scenarioSize: 112, mapList: 0x6F9D0, unitList: 0x8026C, armies: 0x233F1, areas: 0x4A22,
  chips: 0x2AB3A, chipSeasons: 0x1322C, chipLinks: 0x130FC, hexPlain: 0x38332, hexLinked: 0x4342A, mapTiles: 0x3540E, mapTilesAt: 974,
  seaTiles: 0x34E08, seaTilesAt: 0x589, nSea: 24, riverTiles: 0x342B6, riverTilesAt: 0x5A1, nRiver: 30, overTiles: 0x37E64, overTilesAt: 1471, hexLines: 0x39A1E, mapPalette: 0x3822E, mapPaletteSnow: 0x382B0, models: 0x280EC, makers: 0x99AA, intents: 0x20786, tastes: 0x22D54, owners: 0x19B7C, moveCosts: 0x238FA, chipSoil: 0x2AB3A, boardable: 0x19C28, backSteps: 0xAE10, missionIndex: 0x23E5E, missions: 0x23EB6, sceneIndex: 0x252DE, scenes: 0x2539A, errors: 0xEF653, nErrors: 49, icons: 0x5B42A, iconTiles: 0x4852A };

/* --- alphabet --- */
const T = []; for (let i = 0; i < 10; i++) T[i] = String(i);
['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'].forEach((x, i) => T[0x0A + i] = x);
T[0x14] = ' '; for (let i = 0; i < 26; i++) { T[0x15 + i] = String.fromCharCode(65 + i); T[0x2F + i] = String.fromCharCode(97 + i); }
[...'アイウエオカキクケコサシスセソタチツテトナニヌネノァィゥェォガギグゲゴザジズゼゾダヂヅデドハヒフヘホマミムメモヤユヨラリルレロワヲンヴーバビブベボパピプペポャュョッ'].forEach((c, i) => T[0x49 + i] = c);
Object.assign(T, { 0x9B: '.', 0x9D: '-', 0x9E: '/', 0xA5: 'mm', 0xA6: 'kg' });

/* --- large font: 862 characters of 16 × 16 dots from $3C86A --- */
const KANJI = [...'()=$%', 'mm', 'kg', ...'×航空装軌基浮潜弱半輪路不牽引鉄道歩兵雪騎特艦艇固定晴曇雨嵐吹温帯乾燥冷亜寒戦闘機爆撃局地上攻急降下雷輸送対甲車軽巡駆逐自走砲火炎放射重高補給工作列水母揚陸略終了信生産中止画面軍事費配置残り船移動占領合流武処分行性能発進搭載決化改良帰還迎え乗充場侵索敵陣防衛用速度御燃料命弾人程数実取消設去確認内容建物増築要塞撤橋修復架全体図部隊表状況収入開順序番号未記録操天候伏選択始気反器を初級累積目標態通常別可に無しはで使後のみな形こす済違うとため変更総統令核禁投待間接必資材現在耐久最大足他がいるから経験値あ海凍結・れ以途障害時ずま同一点破壊効果援護次首都完、つ計算切墜落て悲劇繰返さ願っ年条約調印閣成立死就任独駐日共協併会談へ割譲解締月宣言本裁判国激東京争封鎖連邦和民主そ単わ区ぎ。だ永続もけ勝ちき負お至広土支千帝束んく々罪訓第や忍ぶ境平的手段よ理政治私力意準備従抗持出拠川渡河保せ予想包囲南方森集早期存敗退滅危断盟強守失得市街突絡線安情報ば英回諸ろ近将来及び影響勢加再参抜北仏じ制権握助粉砕達岸派直家延ざ前迅役二貴団べ央周辺白向域君族襲難遠冬到務島盆業炭田油石遮畔泥ね遂件掃討山脈奪沿率両翼救伊崩喪阻許限功考脱納ぼ精神位押戻着散越優今運源欠駅却飛城馬圧側離促府相展与努晩寝険有味げ利組織秋規模潰希望挺巨指転求少司旧式布告ふぐ新師郊外左む受逆末ほどづ猛歌西抵休養関王誕血苦涙汗提供何ひょ語極電征追小演説犠牲払野原代当練毎留各港元帥倒適過多活躍類恩恵室脅威頑損届由講逃停住属沼快米然棄網黒導陥寄編遅滞親彼瞬除営応迫亡構鋭議差挟困被遣湾捕捉先縮避傾正悪烈怪逮術員峡恐湖絶獄短佐暗殺者刑歳召界奇揮赤申'];
const BIG = c => c < 0xA0 ? c === 0x9C ? ':' : T[c] ?? '?' : KANJI[c - 0xA0] ?? '?';

/* --- approximate transcription of katakana --- */
const RO = {}; ('ア a イ i ウ u エ e オ o カ ka キ ki ク ku ケ ke コ ko サ sa シ shi ス su セ se ソ so タ ta チ chi ツ tsu テ te ト to ナ na ニ ni ヌ nu ネ ne ノ no ' +
 'ガ ga ギ gi グ gu ゲ ge ゴ go ザ za ジ ji ズ zu ゼ ze ゾ zo ダ da ヂ ji ヅ zu デ de ド do ハ ha ヒ hi フ fu ヘ he ホ ho マ ma ミ mi ム mu メ me モ mo ヤ ya ユ yu ヨ yo ' +
 'ラ ra リ ri ル ru レ re ロ ro ワ wa ヲ o ン n ヴ vu バ ba ビ bi ブ bu ベ be ボ bo パ pa ピ pi プ pu ペ pe ポ po').split(' ').forEach((x, i, a) => { if (i % 2 === 0) RO[x] = a[i + 1]; });
const SMALL = { 'ァ': 'a', 'ィ': 'i', 'ゥ': 'u', 'ェ': 'e', 'ォ': 'o', 'ャ': 'ya', 'ュ': 'yu', 'ョ': 'yo' };
const known = new Map();                                  // the same names come back at each search
function romaji(s) { let r = known.get(s); if (r === undefined) known.set(s, r = spell(s)); return r; }
function spell(s) {
  let o = '', dbl = false;
  for (const c of s) {
    if (c === 'ッ') { dbl = true; continue; }
    if (SMALL[c]) { const y = SMALL[c]; o = y[0] === 'y' ? (/(sh|ch|j)i$/.test(o) ? o.slice(0, -1) + y[1] : o.replace(/[aiueo]$/, '') + y) : o.replace(/[aiueo]$/, '') + y; continue; }
    if (c === 'ー') { const v = o.match(/[aiueo]$/); o += v ? v[0] : '-'; continue; }
    let r = RO[c] || c; if (dbl && RO[c]) r = r[0] + r; dbl = false; o += r;
  }
  return o;
}

function open(d) {
  const w = a => d[a] << 8 | d[a + 1], l = a => (w(a) * 65536 + w(a + 2));
  const text = (a, n) => { let s = ''; for (let i = 0; i < n; i++) s += T[d[a + i]] ?? '?'; return s.replace(/ +/g, ' ').trim(); };
  const unit = i => {
    const a = AT.units + i * AT.unitSize, b = d[a + 0x12], c = w(a + 0x10);
    return { i, a, name: text(a, 8), speed: d[a + 8], airDef: d[a + 9], groundDef: d[a + 10], xB: d[a + 11], fuel: d[a + 12], move: d[a + 13], price: w(a + 14),
      cargo: { c, }, search: b >> 4, size: b & 15, x13: d[a + 0x13], pic: w(a + 0x14), nation: d[AT.models + 12 * i + 6], kind: d[a + 0x16], flags: [d[a + 0x17], d[a + 0x18], d[a + 0x19]],
      weapons: [0, 1, 2, 3].map(k => w(a + 0x1A + 2 * k)), raw: d.slice(a, a + 34) };
  };
  const weapon = i => {
    const a = AT.weapons + i * AT.weaponSize, r = d[a + 9] >> 4, p = d[a + 9] & 15;
    return { i, a, name: text(AT.weaponNames + 8 * d[a], 8), id: d[a], x1: d[a + 1], air: d[a + 2], armour: d[a + 3], men: d[a + 4], ship: d[a + 5], sub: d[a + 6],
      x7: d[a + 7], x8: d[a + 8], range: r, hit: r > 1 ? p * 10 : p, ammo: [d[a + 10], d[a + 11], d[a + 12], d[a + 13]], raw: d.slice(a, a + 14) };
  };
  const terrain = i => ({ i, name: text(AT.terrainNames + 8 * i, 8), def: d[AT.terrainDef + i] });

  /* Patterns: routine $5B30, compression known as "Nemesis". */
  function tiles(a) {
    let n = w(a); a += 2; const xor = n & 0x8000; n = (n & 0x7FFF) * 32; const code = new Map(); let v = 0, b;
    while ((b = d[a++]) !== 0xFF) { if (b & 0x80) { v = b & 15; b = d[a++]; } const len = b & 15, rep = (b >> 4 & 7) + 1; code.set(len * 256 + d[a++], [rep, v]); }
    const out = new Uint8Array(n * 2); let o = 0, bit = 0;
    const get = () => { const x = d[a] >> (7 - bit) & 1; if (++bit === 8) { bit = 0; a++; } return x; };
    while (o < out.length) {
      let c = 0, len = 0, r;
      for (;;) { c = c << 1 | get(); len++; if (len === 6 && c === 0x3F) { let x = 0; for (let k = 0; k < 7; k++) x = x << 1 | get(); r = [(x >> 4) + 1, x & 15]; break; } r = code.get(len * 256 + c); if (r) break; if (len > 8) throw Error('unknown pattern code'); }
      for (let k = 0; k < r[0] && o < out.length; k++) out[o++] = r[1];
    }
    if (xor) for (let i = 8; i < out.length; i++) out[i] ^= out[i - 8];
    return out;                                    /* one byte per dot, 64 per pattern */
  }
  /* Tilemaps: routine $5C60, compression known as "Enigma". */
  function map(a) {
    const bits = d[a], mask = d[a + 1]; let inc = w(a + 2); const com = w(a + 4); a += 6; const out = []; let bit = 0;
    const get = n => { let x = 0; while (n--) { x = x << 1 | (d[a] >> (7 - bit) & 1); if (++bit === 8) { bit = 0; a++; } } return x; };
    const lit = () => { let f = 0; for (let k = 4; k >= 0; k--) if (mask >> k & 1) f |= get(1) << (11 + k); return (f + get(bits)) & 0xFFFF; };
    for (;;) {
      if (!get(1)) { const c = get(1), n = get(4) + 1; for (let k = 0; k < n; k++) out.push(c ? com : inc++); continue; }
      const m = get(2), n = get(4);
      if (m === 3) { if (n === 15) return out; for (let k = 0; k <= n; k++) out.push(lit()); continue; }
      let v = lit(); for (let k = 0; k <= n; k++) { out.push(v & 0xFFFF); v += [0, 1, -1][m]; }
    }
  }
  /* Picture of a unit: routine $F3E8. */
  function picture(id) {
    const e = AT.pictures + 4 * id, g = w(e), sub = d[e + 2], t = tiles(l(AT.tiles + 4 * g)), m = map(l(AT.maps + 4 * g));
    let s = l(AT.sizes + 4 * g), o = 0; for (let k = 0; k < sub; k++, s += 3) o += d[s + 1] * d[s + 2];
    const W = d[s + 1], H = d[s + 2]; if (W * H > 256 || o + W * H > m.length) return { broken: true, w: W, h: H };
    const px = new Uint8Array(W * H * 64);
    for (let y = 0; y < H * 8; y++) for (let x = 0; x < W * 8; x++) { const c = m[o + (y >> 3) * W + (x >> 3)]; px[y * W * 8 + x] = t[(c & 0x7FF) * 64 + (y & 7) * 8 + (x & 7)]; }
    const pal = [0, 0, 0x0EEE]; for (let k = 0; k < 10; k++) pal[3 + k] = w(AT.palettes + g * 20 + 2 * k);
    return { w: W * 8, h: H * 8, px, pal };
  }

  /* --- scenarios: 112-byte record, read by $6488 and $650E --- */
  /* Maps and texts: routine $7B98, LZSS with a 4 KB window. */
  function lzss(a) {
    let n = w(a), f = 0, k = 0, p = 0xFEE; a += 2; const win = new Uint8Array(4096), out = [];
    const put = x => { out.push(x); win[p] = x; p = p + 1 & 0xFFF; };
    while (n >= 0) {
      if (!k) { f = d[a++]; k = 8; n--; } k--;
      const lit = f & 0x80; f = f << 1 & 0xFF;
      if (lit) put(d[a++]); else { const c = w(a); a += 2; n--; let q = c >> 4; for (let m = (c & 15) + 3; m--;) { put(win[q]); q = q + 1 & 0xFFF; } } n--;
    } return Uint8Array.from(out);
  }
  const scenario = i => {
    const a = AT.scenarios + i * AT.scenarioSize, map = d[a + 8]; let u = l(AT.unitList + 4 * map);
    const sides = [...Array(8).keys()].map(k => {
      const b = a + 0x20 + 10 * k, s = { k, army: d[b], name: text(AT.armies + 9 * d[b], 8), nation: d[b + 1], max: d[b + 2], team: d[b + 3], x: d[b + 4], y: d[b + 5], funds: w(b + 6), mask: d[b + 8], units: [] };
      if (s.team) { while (d[u] < 0x80) { s.units.push({ y: d[u], x: d[u + 1] >> 2, type: (d[u + 1] & 3) << 8 | d[u + 2] }); u += 3; } u++; }
      return s;
    });
    return { i, a, name: text(a, 8), map, date: [1900 + d[a + 9], d[a + 10], d[a + 11]], turns: d[a + 12], early: d[a + 13], climate: d[a + 14], x0: d[a + 15], x1: d[a + 16], y0: d[a + 17], y1: d[a + 18],
      next: [0, 1, 2].map(k => ({ text: d[a + 19 + 2 * k], to: d[a + 20 + 2 * k] })), sides, area: [0, 1, 2, 3].map(k => [w(AT.areas + 32 * i + 4 * k), w(AT.areas + 32 * i + 4 * k + 2)]) };
  };
  const mapOf = s => lzss(l(AT.mapList + 4 * s.map)).slice(0, 4096);
  const chipTerrain = (c, ground) => d[AT.chips + 12 * (c & 127) + 2 * ground + 1];

  /* Drawing a cell: routine $12EDA. Returns the 6 patterns of the background and, if any, those on top (bridges, ports). */
  const NEAR = [[64, 63, -1, -65, -64, 1], [65, 64, -1, -64, -63, 1]];
  function hex(m, x, y, ground) {
    const at = y * 64 + x, c = m[at] & 127, link = q => l(AT.chipLinks + 4 * ((q >= 0 && q < 4096 ? m[q] : 0) & 127)) >>> 0, near = NEAR[y & 1];
    const id = d[AT.chipSeasons + 70 * ground + c]; let a = AT.hexPlain, n = id, over = null;
    if (id & 128) {
      const v = l(AT.chipLinks + 4 * c) >>> 0, mask = ((v & 0xFF00FFFF) | (v >>> 24) << 16) >>> 0; n = 0;
      for (const q of near) n = n << 1 | ((mask & link(at + q)) === 0 ? 1 : 0);
      a = AT.hexLinked + (id & 127) * 0x300;
      if (mask & 0x80000000) {
        const other = mask & 0x20000000, t = other ? 0x00060300 : 0x00080002; let k = 2; while (k > 0 && !(link(at + near[2 - k]) & t)) k--;
        const b = (other ? 0x25E3 : 0x25BF) + 6 * k + (mask & 0x10000000 ? 18 : 0); over = [b, b + 2, b + 4, b + 1, b + 3, b + 5];
      }
    }
    return { base: [0, 1, 2, 3, 4, 5].map(k => w(a + 12 * n + 2 * k)), over };
  }
  let gfx;
  function mapGraphics() {
    if (gfx) return gfx;
    const pal = a => { const p = Array(64).fill(0), s = d[a] , n = d[a + 1]; for (let k = 0; k <= n; k++) p[(s >> 1) + k] = w(a + 2 + 2 * k); return p; };
    const line = new Uint8Array(384); for (let k = 0; k < 384; k++) line[k] = d[AT.hexLines + (k >> 1)] >> (k & 1 ? 0 : 4) & 15;
    /* background: compressed patterns, then the first image of the sea and rivers, which the game animates ($5400) */
    const m0 = tiles(AT.mapTiles), base = new Uint8Array((0x5BF - AT.mapTilesAt) * 64); base.set(m0);
    for (const [a, at, n] of [[AT.seaTiles, AT.seaTilesAt, AT.nSea], [AT.riverTiles, AT.riverTilesAt, AT.nRiver]]) for (let k = 0; k < n * 64; k++) base[(at - AT.mapTilesAt) * 64 + k] = d[a + (k >> 1)] >> (k & 1 ? 0 : 4) & 15;
    return gfx = { line, base, over: tiles(AT.overTiles), pal: [pal(AT.mapPalette), pal(AT.mapPaletteSnow)] };
  }
  /* Small picture of a unit on the map: routine $12D00, 3 × 2 uncompressed patterns, stored by columns. */
  function icon(pic) {
    const px = new Uint8Array(24 * 16);
    for (let k = 0; k < 6; k++) { const t = AT.iconTiles + 32 * w(AT.icons + 12 * pic + 2 * k); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) px[((k & 1) * 8 + y) * 24 + (k >> 1) * 8 + x] = d[t + y * 4 + (x >> 1)] >> (x & 1 ? 0 : 4) & 15; }
    return px;
  }

  /* --- combat: $D6B2 to $D992, checked on 40,000 fights (tests/test_combat.js) --- */
  const cls = u => u.flags[0] & 15, flies = u => !!(u.flags[2] & 2), eff = (w, c) => [w.air, w.armour, w.men, w.ship, w.sub][c];
  const storm = t => t === 3 || t === 5;                                       /* weather: 0 sun, 1 clouds, 2 rain, 3 storm, 4 snow, 5 blizzard */
  const allowed = (a, t, sky) => !(flies(a) && storm(sky)) && !(sky && flies(a) !== flies(t)) && !(a.kind >= 0x25 && a.kind < 0x2A && storm(sky));   /* $DE4A */
  const rate = (w, t) => cls(t) ? w.x7 & 15 : w.x7 >> 4;                        /* rounds per vehicle */
  function chance(a, w, t, ea, et, shelter, sky) {                             /* $DEA0 */
    if (!allowed(a, t, sky)) return { power: 0, base: 0, armour: 0, shelter: 0, hit: 0 };
    const c = cls(t), base = eff(w, c), power = Math.max(0, base + Math.floor(ea / 10) - Math.floor(et / 20)), armour = cls(a) ? t.groundDef : t.airDef, cover = c && w.x1 !== 0x1E ? shelter : 0;
    return { power, base, armour, shelter: cover, hit: Math.min(100, Math.floor((100 - armour) * power * (100 - cover) / 10000)) };
  }
  function reply(t, a, ammo, sky) {                                            /* $DD7E; the product is held in one byte, hence the & 255 */
    if (!allowed(t, a, sky)) return -1; let best = 0, k = -1;
    t.weapons.forEach((n, i) => { const w = weapon(n), v = w.range < 2 && ammo[i] ? rate(w, a) * eff(w, cls(a)) & 255 : 0; if (v > best) { best = v; k = i; } }); return k;
  }
  /* o: a, t (records); wa, wt (index of the weapon; wt = -1 no retaliation, absent = automatic); na, nt; ea, et; ga, gt (terrain protection); sky; dist */
  function setup(o) {
    const w = weapon(o.a.weapons[o.wa]), far = w.range > 1, k = far ? -1 : o.wt ?? reply(o.t, o.a, o.t.weapons.map(n => weapon(n).ammo[0]), o.sky), v = k < 0 ? null : weapon(o.t.weapons[k]);
    const A = { ...chance(o.a, w, o.t, o.ea, o.et, o.gt, o.sky), weapon: w, rate: rate(w, o.t), first: w.raw[9] & 15 }, T = v ? { ...chance(o.t, v, o.a, o.et, o.ea, o.ga, o.sky), weapon: v, rate: rate(v, o.a), first: v.raw[9] & 15 } : { hit: 0, rate: 0, first: 0, weapon: null };
    return { A, T, far, can: allowed(o.a, o.t, o.sky), aim: far ? Math.max(0, Math.min(100, (w.raw[9] & 15) * 10 - 5 * (o.dist - 2) + Math.floor(o.ea / 10) - (storm(o.sky) ? 20 : 0))) : 100, order: Math.sign(A.first - T.first) };
  }
  function gain(e, own, left, p0, p1, n, killed, other) {                      /* $DF82 */
    if (!left) return e; let g = p0 ? Math.floor(((Math.floor(p1 / p0) + 10 & 255) + (other >> 1) & 255) * killed / own) : 0; g = (g & 255) + (Math.floor(n * p1 / own) >> 1) & 255; return Math.min(250, e + g);
  }
  /* One combat: rnd() returns a draw from 0 to 65535. */
  function fight(o, rnd) {
    const s = setup(o); let la = o.na, lt = o.nt; const fire = (n, r, p, left) => { for (let k = n * r; k--;) if (rnd() % 100 < p && left) left--; return left; };
    if (s.order > 0) { lt = fire(o.na, s.A.rate, s.A.hit, o.nt); la = fire(lt, s.T.rate, s.T.hit, o.na); }
    else if (s.order < 0) { la = fire(o.nt, s.T.rate, s.T.hit, o.na); lt = fire(la, s.A.rate, s.A.hit, o.nt); }
    else { lt = fire(o.na, s.A.rate, s.A.hit, o.nt); la = fire(o.nt, s.T.rate, s.T.hit, o.na); }
    const ea = gain(o.ea, o.na, la, s.A.hit, s.T.hit, o.nt, o.nt - lt, o.et); return { la, lt, ea, et: gain(o.et, o.nt, lt, s.T.hit, s.A.hit, o.na, o.na - la, ea) };
  }
  /* Exact probabilities of the survivors, once the shot has landed on the right cell. */
  function odds(o) {
    const s = setup(o), left = (n, p, m) => { let d = [1]; for (let i = 0; i < n; i++) { const e = Array(Math.min(d.length + 1, m + 1)).fill(0); d.forEach((v, k) => { e[k] += v * (1 - p); e[Math.min(k + 1, m)] += v * p; }); d = e; } const r = Array(m + 1).fill(0); d.forEach((v, k) => r[m - k] += v); return r; };
    const pa = Array(o.na + 1).fill(0), pt = Array(o.nt + 1).fill(0), A = n => left(n * s.A.rate, s.A.hit / 100, o.nt), T = n => left(n * s.T.rate, s.T.hit / 100, o.na);
    if (s.order > 0) A(o.na).forEach((v, k) => { pt[k] += v; T(k).forEach((x, j) => pa[j] += v * x); }); else if (s.order < 0) T(o.nt).forEach((v, k) => { pa[k] += v; A(k).forEach((x, j) => pt[j] += v * x); }); else { A(o.na).forEach((v, k) => pt[k] = v); T(o.nt).forEach((v, k) => pa[k] = v); }
    return { ...s, pa, pt };
  }

  /* --- interface texts: length - 1, then codes; from $FD on a code takes two bytes ($81B8) --- */
  function label(a) { let n = d[a++] + 1, s = ''; while (n--) { let c = d[a++]; if (c >= 0xFD) c = (c - 0xFD) * 256 + d[a++] + 0xFD; s += BIG(c); } return { s: s.trim(), next: a }; }
  const errors = () => { const r = []; let a = AT.errors; for (let i = 0; i < AT.nErrors; i++) { const t = label(a); r.push(t.s.replace(/^エラー\d+\s*/, '')); a = t.next; } return r; };
  /* --- skills --- */
  const GEAR = { tank: 0x82, works: 0x83, glider: 0x84, goods: 0x85, atom: 0x21 };
  function skills(u) {
    const c = w(u.a + 0x10), f1 = u.flags[1], f2 = u.flags[2], arms = u.weapons.filter(Boolean).map(weapon), gear = k => Math.max(0, ...arms.filter(x => x.x1 === GEAR[k]).map(x => Math.max(...x.ammo)));
    return { capture: !!(f2 & 1), works: !!(f2 & 8), supplies: f2 >> 6, gets: f1 >> 2 & 3, fuelOnly: !!(f1 & 16), base: f1 & 3, load: f1 >> 5, whole: !!(f2 & 16),
      cargo: { men: c & 7, tank: c >> 3 & 7, truck: c >> 6 & 7, plane: c >> 9 & 7, gun: c >> 12 & 7 }, gear: { tank: gear('tank'), works: gear('works'), glider: gear('glider'), goods: gear('goods'), atom: gear('atom') },
      far: Math.max(0, ...arms.map(x => x.range)), bombs: arms.filter(x => [6, 7, 0x20, 0x21].includes(x.x1)), torpedo: arms.some(x => x.x1 >= 0x1A && x.x1 <= 0x1C), since: [1900 + d[AT.models + 12 * u.i + 4], d[AT.models + 12 * u.i + 5]] };
  }
  /* --- movement ($193E2) ---
     o: map (64 × 64), ground, sky, units [{ y, x, t (record), n, ammo, side, hidden, aboard, cargo [indexes] }], me (index), budget, mask (sides allied to the player, their own included)
     returns dist (255: out of reach) and flag, like $FF5000 and $FF7000. bit 0: can stop there; 1: can board there; 2: an enemy to attack next to it;
     3: zone of an enemy, must stop; 6: in reach; 7: zone of a hidden enemy */
  const steps = i => i & 64 ? [i + 65, i - 63, i - 1, i - 64, i + 64, i + 1] : [i - 65, i + 63, i + 1, i + 64, i - 1, i - 64];
  const ring = (y, x) => { const o = y & 1, v = (b, a) => a < 0 || a > 63 || b < 0 || b > 63 ? 0xFFFF : b * 64 + a; return [v(y, x), v(y + 1, x - 1 + o), v(y, x - 1), v(y - 1, x - 1 + o), v(y + 1, x + o), v(y, x + 1), v(y - 1, x + o)]; };
  const stepCost = (move, chip, ground) => chip & 128 ? 255 : d[AT.moveCosts + 60 * move + d[AT.chipSoil + 12 * chip + 2 * ground]];
  function threat(a, t, ammo, sky, ground) {                                   /* $DD7E: can a hurt t? */
    if (!allowed(a, t, sky)) return 0; let best = 0;
    a.weapons.forEach((n, i) => { const x = weapon(n), sub = x.x1 >= 0x1A && x.x1 < 0x1D; if (x.range < 2 && ammo[i] && !(sub && ground === 5)) best = Math.max(best, rate(x, t) * eff(x, cls(t)) & 255); }); return best;
  }
  function room(o, e, klass) {                                                 /* $19564: is there a slot aboard e for this class? */
    let c = w(e.t.a + 0x10); const k = e.t.weapons.findIndex(n => weapon(n).x1 === GEAR.glider), left = [0, 0, 0, 0, 0, 0, 0]; let all = 0;
    if (k >= 0) c = c + 0x1041 * e.ammo[k] & 0xFFFF;
    for (const q of e.cargo || []) { const l = o.units[q].t.flags[1] >> 5; if (l) left[l - 1]++; all++; }
    return Math.max(...[0, 3, 6, 9, 12].map(z => c >> z & 7)) > all && (c >> 3 * klass & 7) > left[klass];
  }
  function reach(o) {
    const me = o.units[o.me], u = me.t, dist = new Uint8Array(4096).fill(255), flag = new Uint8Array(4096), cost = Uint8Array.from(o.map, c => stepCost(u.move, c, o.ground)), foe = c => !(o.mask >> c & 1);
    for (const e of o.units) if (e && foe(e.side) && !e.aboard && threat(e.t, u, e.ammo, o.sky, o.ground)) for (const i of ring(e.y, e.x)) if (i !== 0xFFFF) flag[i] |= e.hidden ? 128 : 8;
    const from = me.y * 64 + me.x, q = [from]; dist[from] = 0;
    for (let k = 0; k < q.length; k++) { const i = q[k]; for (const j of steps(i)) { if (j < 0 || j > 4095 || cost[j] === 255) continue; const n = dist[i] + cost[j]; if (n > o.budget || dist[j] <= n) continue; dist[j] = n; if (flag[j] & 15) continue; flag[j] |= 1; q.push(j); } flag[i] &= ~1; }
    for (let i = 0; i < 4096; i++) flag[i] = dist[i] === 255 ? 0 : flag[i] | 0x41;
    for (const e of o.units) {
      if (!e || e === me || e.aboard) continue; const i = e.y * 64 + e.x;
      if (e.side === me.side) {
        const k = (u.flags[1] >> 5) - 1, deck = d[e.t.a + 0x12] & 15;
        const ok = k >= 0 && room(o, e, k) && (e.t.flags[2] & 16 || e.n * (deck < 10 ? 2 : 1) >= me.n) && flag[i] && o.map[i] < 0x45 && d[AT.boardable + 6 * d[AT.chipSoil + 12 * o.map[i] + 2 * o.ground + 1] + (e.t.flags[0] >> 4)];
        flag[i] = ok ? flag[i] & ~5 | 2 : flag[i] & 0xB8;
      } else if (!foe(e.side)) flag[i] &= 0xB8;
      else { flag[i] &= e.hidden ? 0xC8 : 0x88; if (!e.hidden) for (const j of ring(e.y, e.x).slice(1)) if ((j & 255) !== 255 && flag[j] & 1) flag[j] |= 4; }
    }
    flag[from] &= ~8; return { dist, flag, cost };
  }
  /* path followed to cell i ($AD92), then ambush ($AB34): returns the cell where the unit really stops */
  function route(r, i) {
    const path = [i];
    for (;;) {
      const c = path[path.length - 1], left = r.dist[c] - r.cost[c] & 255; if (!r.dist[c]) break;
      const y = c >> 6, x = c & 63, at = AT.backSteps + (x & 1 ? 0 : 12) + (y & 1 ? 0 : 24); let n = -1;
      for (let k = 0; k < 6 && n < 0; k++) { const j = c + (w(at + 2 * k) << 16 >> 16); if (!(r.flag[j] & 8) && r.dist[j] === left) n = j; }
      if (n < 0) break; path.push(n);
    }
    path.reverse(); let k = path.findIndex((c, q) => r.flag[c] & 128); const seen = k >= 0; if (k < 0) k = path.length - 1; let hit = false;
    while (k > 0 && !(r.flag[path[k]] & 3)) { k--; hit = true; }
    return { path: path.slice(0, k + 1), end: path[k], hit, trap: seen && !!(r.flag[path[k]] & 128) };
  }
  /* can nation n build a model of nation m? bit table at $99AA, read by $989A */
  const makes = (n, m) => !!(l(AT.makers + 4 * m) >>> n & 1);
  /* computer: taste of type a for attacking type t (0 never … 5 always), and word displayed during a pass */
  const taste = (a, t) => d[l(AT.tastes + 4 * a) + t], intent = i => label(l(AT.intents + 4 * i)).s;
  /* every "capital" cell of a side: it only falls with the last one */
  const capitals = s => { const m = mapOf(s), r = {}; m.forEach((c, i) => { const o = d[AT.owners + (c & 127)]; if (c < 128 && (o & 0xF0) === 0xA0) (r[o & 15] ??= []).push([i & 63, i >> 6]); }); return r; };
  /* mission orders and scenes: one byte per line (number of characters - 1; bit 7: empty line; bit 6: last line) */
  const packed = {};
  function story(kind, i) {
    const [ix, at] = kind === 'mission' ? [AT.missionIndex, AT.missions] : [AT.sceneIndex, AT.scenes], b = packed[kind] ??= lzss(at), out = []; let p = w(ix + 2 * i);
    for (;;) {
      const k = b[p++]; let s = '';
      if (!(k & 0x80)) for (let n = (k & 63) + 1; n--;) { let c = b[p++]; if (c >= 0xFD) c = (c - 0xFD) * 256 + b[p++] + 0xFD; s += BIG(c); }
      out.push(s); if (k & 0x40) return out;
    }
  }
  /* the two endings ($151E): 0 normal, 1 hidden. Texts, then a photo of 144 × 112 dots; the credits ($1BB0) have 18 cards. */
  function ending(i) {
    const out = []; let a = [0xEFC70, 0xEFE89][i]; for (let n = [27, 8][i]; n--;) { const t = label(a); out.push(t.s); a = t.next; }
    return { lines: out, photo: plate([0xE5EA2, 0xE6BC4][i], [0xE6B44, 0xE7890][i], 18, 14, 0xCFFDA, 10) };
  }
  const portrait = () => plate(0xD3C04, 0xD4908, 40, 28, 0xD49BC, 6);
  function plate(t, m, W, H, p, n) {
    const T = tiles(t), M = map(m), px = new Uint8Array(W * H * 64);
    for (let y = 0; y < H * 8; y++) for (let x = 0; x < W * 8; x++) { const c = M[(y >> 3) * W + (x >> 3)]; px[y * W * 8 + x] = T[(c & 0x7FF) * 64 + (c & 0x1000 ? 7 - (y & 7) : y & 7) * 8 + (c & 0x800 ? 7 - (x & 7) : x & 7)] ?? 0; }
    return { w: W * 8, h: H * 8, px, pal: Array.from({ length: 16 }, (_, k) => k < n ? w(p + 2 * k) : 0) };
  }
  const credits = () => Array.from({ length: 18 }, (_, p) => { let a = l(0xEDD86 + 4 * p), s = ''; for (; d[a] !== 0xFF; a++) s += d[a] < 4 ? `<${d[a]}>` : String.fromCharCode(d[a]); return s; });
  return { d, AT, ending, portrait, credits, reach, route, stepCost, threat, story, taste, intent, capitals, makes, label, errors, skills, cls, allowed, reply, setup, fight, odds, text, lzss, scenario, mapOf, chipTerrain, hex, mapGraphics, icon, scenarios: Array.from({ length: AT.nScenarios }, (_, i) => scenario(i)), unit, weapon, terrain, tiles, map, picture, units: Array.from({ length: AT.nUnits }, (_, i) => unit(i)), weapons: Array.from({ length: AT.nWeapons }, (_, i) => weapon(i)) };
}
root.AD = { SHA1, AT, open, romaji };
})(typeof window === 'undefined' ? module.exports : window);
