"""Translates the cartridge's 68000 program into C, instruction by instruction.
Usage: python3 engine/translate.py ROM   ->  build/engine.c, build/engine.so (never committed: they derive from the ROM)
The disassembly comes from explorer/m68k.js; this file contains no instruction from the game."""
import json, os, re, subprocess, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '..'); BUILD = os.path.join(ROOT, 'build')
MASK = {'b': 0xff, 'w': 0xffff, 'l': 0xffffffff}; BYTES = {'b': 1, 'w': 2, 'l': 4}; TOP = {'b': 7, 'w': 15, 'l': 31}; CT = {'b': 'int8_t', 'w': 'int16_t', 'l': 'int32_t'}
COND = dict(eq='z', ne='!z', cs='c', cc='!c', mi='n', pl='!n', hi='(!c&&!z)', ls='(c||z)', lt='(n!=v)', ge='(n==v)', gt='(!z&&n==v)', le='(z||n!=v)', vs='v', vc='!v')
num = lambda t: (lambda s: -int(s[1:].replace('$', '0x'), 0) if s[0] == '-' else int(s.replace('$', '0x'), 0))(t.lstrip('#'))
REG = {f'{k}{i}' for k in 'DA' for i in range(8)}

class Op:
    """One operand: set-up, read, write. `ext`: address of its first extension word."""
    def __init__(s, t, z, ext, v):
        s.pre = ''; s.post = ''; s.t = t; s.z = z; m = MASK[z]; s.addr = None
        if t in REG:
            s.get = f'({t}&{m}u)' if z != 'l' else t
            s.put = (lambda r: f'{t}={r};') if z == 'l' or t[0] == 'A' else (lambda r: f'{t}=({t}&~{m}u)|(({r})&{m}u);'); return
        if t[0] == '#': s.get = f'{num(t) & m}u'; return
        n = BYTES[z]; e = v
        if g := re.fullmatch(r'\((A\d)\)\+', t): k = 2 if z == 'b' and g[1] == 'A7' else n; s.pre = f'{e}={g[1]};{g[1]}+={k};'
        elif g := re.fullmatch(r'-\((A\d)\)', t): k = 2 if z == 'b' and g[1] == 'A7' else n; s.pre = f'{g[1]}-={k};{e}={g[1]};'
        else: s.pre = f'{e}={address(t, ext)};'
        s.addr = e; s.get = f'rd{8*n}({e})'; s.put = lambda r: f'wr{8*n}({e},{r});'
def address(t, ext):
    if g := re.fullmatch(r'\$([0-9a-f]+)\.([wl])', t):
        x = int(g[1], 16); return f'{x | (0xffff0000 if g[2] == "w" and x & 0x8000 else 0):#x}u'
    if g := re.fullmatch(r'\$([0-9a-f]+)', t): return f'0x{g[1]}u'
    p = t.strip('()').split(','); d = 0
    if p[0] not in REG: d = num(p.pop(0))
    base = f'{ext:#x}u' if p[0] == 'PC' else p[0]; x = ''
    if len(p) > 1: r, k = p[1].split('.'); x = f'+(uint32_t)(int32_t){"(int16_t)" if k == "w" else ""}{r}'
    return f'({base}+{d & 0xffffffff:#x}u{x})'
def reglist(t):
    out = []
    for q in t.split('/'):
        a, _, b = q.partition('-'); b = b or a; out += [f'{a[0]}{i}' for i in range(int(a[1]), int(b[1])+1)]
    return sorted(set(out), key=lambda r: (r[0] == 'A', r[1]))
def split(t):
    out, d, s = [], 0, ''
    for c in t:
        d += (c == '(') - (c == ')')
        if c == ',' and not d: out.append(s.strip()); s = ''
        else: s += c
    return [x.replace(' ', '') for x in out + ([s.strip()] if s.strip() else [])]
logic = lambda z: f'n=r>>{TOP[z]}&1;z=!r;v=c=0;'

class Tr:
    def __init__(s, ins, entries):
        s.ins = ins; s.lab = set(entries); s.miss = set()
        for a, (k, t) in ins.items():
            o = t.split()[0]
            if o in ('rts', 'rte', 'rtr', 'jmp') or o == 'bra': s.lab.add(a+k)     # what follows an exit is only reached by a jump, possibly a computed one
            if o in ('bsr', 'jsr'): s.lab.add(a+k)
            if g := re.match(r'(b(?:ra|sr|[a-z]{2})|dbra|jsr|jmp)\s+(?:D\d,\s*)?\$([0-9a-f]+)', t): s.lab.add(int(g[2], 16))
            if (g := re.search(r'PC\); \(\$([0-9a-f]+)\)', t)) and o in ('jsr', 'jmp'): s.lab.add(int(g[1], 16))
    def go(s, a): return f'goto L{a:x};' if a in s.ins else (s.miss.add(a), f'{{pc={a:#x};goto lost;}}')[1]
    def one(s, a):
        k, t = s.ins[a]; t, _, score = t.partition(';'); op, _, rest = t.strip().partition(' '); o, _, z = op.partition('.'); p = split(rest); nxt = a+k
        if o in ('nop', 'reset', 'stop'): return ''
        if o == 'rts': return 'pc=rd32(A7);A7+=4;goto dispatch;'
        if o in ('rte', 'rtr'): return 'setccr(rd16(A7));pc=rd32(A7+2);A7+=6;goto dispatch;'
        if o in ('bsr', 'jsr', 'jmp'):
            push = '' if o == 'jmp' else f'A7-=4;wr32(A7,{nxt:#x}u);'
            if g := re.fullmatch(r'\$([0-9a-f]+)(\.[wl])?', p[0]): return push + s.go(int(g[1], 16))
            if g := re.search(r'\(\$([0-9a-f]+)\)', score): return push + s.go(int(g[1], 16))
            return f'pc={address(p[0], a+2)};{push}goto dispatch;'
        if o == 'bra': return s.go(num(p[0]))
        if o == 'dbra': r = p[0]; return f'{{uint32_t q=({r}-1)&0xffff;{r}=({r}&0xffff0000u)|q;if(q!=0xffff){s.go(num(p[1]))}}}'
        if o[0] == 'b' and o[1:] in COND: return f'if({COND[o[1:]]}){s.go(num(p[0]))}'
        if o[0] == 's' and o[1:] in ('t', 'f', *COND) and len(p) == 1:
            d = Op(p[0], 'b', a+2, 'e'); return f'{{{d.pre}{d.put(dict(t="255", f="0").get(o[1:]) or COND[o[1:]]+"?255:0")}}}'
        if o == 'lea': return f'{p[1]}={address(p[0], a+2)};' if p[0][0] != '(' or p[0].strip('()') not in REG else f'{p[1]}={p[0].strip("()")};'
        if o == 'pea': return f'{{uint32_t q={address(p[0], a+2)};A7-=4;wr32(A7,q);}}'
        if o == 'link': return f'A7-=4;wr32(A7,{p[0]});{p[0]}=A7;A7+={num(p[1]) & 0xffffffff:#x}u;'
        if o == 'unlk': return f'A7={p[0]};{p[0]}=rd32(A7);A7+=4;'
        if o == 'exg': return f'r={p[0]};{p[0]}={p[1]};{p[1]}=r;'
        if o == 'swap': return f'r={p[0]}>>16|{p[0]}<<16;{p[0]}=r;' + logic('l')
        if o == 'ext': return (f'r=(uint32_t)(int32_t)(int16_t){p[0]};{p[0]}=r;' if z == 'l' else f'r=(uint16_t)(int16_t)(int8_t){p[0]};{p[0]}=({p[0]}&0xffff0000u)|r;') + logic(z)
        if o in ('move', 'andi', 'ori', 'eori') and (p[-1] in ('SR', 'CCR') or p[0] == 'SR'):
            if p[0] == 'SR': d = Op(p[1], 'w', a+2, 'e'); return f'{{{d.pre}{d.put("ccr()|0x2000")}}}'
            q = Op(p[0], 'w', a+2, 'e'); w = q.get; return f'{{{q.pre}setccr({w if o == "move" else "ccr()" + dict(andi="&", ori="|", eori="^")[o] + w});}}'
        if o == 'movem':
            n = BYTES[z]
            if p[0][0] in 'DA' and p[0][:2] in REG:
                R = reglist(p[0])
                if g := re.fullmatch(r'-\((A\d)\)', p[1]): return '{uint32_t q=%s;' % g[1] + ''.join(f'q-={n};wr{8*n}(q,{r});' for r in reversed(R)) + f'{g[1]}=q;}}'
                return f'{{uint32_t q={address(p[1], a+4) if p[1][1:3] not in REG or "," in p[1] else p[1][1:3]};' + ''.join(f'wr{8*n}(q,{r});q+={n};' for r in R) + '}'
            R = reglist(p[1]); g = re.fullmatch(r'\((A\d)\)(\+?)', p[0]); q = g[1] if g else address(p[0], a+4)
            return f'{{uint32_t q={q};' + ''.join((f'{r}=rd32(q);' if z == 'l' else f'{r}=(uint32_t)(int32_t)(int16_t)rd16(q);')+f'q+={n};' for r in R) + (f'{g[1]}=q;' if g and g[2] else '') + '}'
        if o in ('move', 'movea', 'moveq'):
            if o == 'moveq': return f'r={num(p[0]) & 0xffffffff:#x}u;{p[1]}=r;' + logic('l')
            q = Op(p[0], z, a+2, 'e')
            if p[1][0] == 'A': return f'{{{q.pre}{p[1]}={q.get if z == "l" else "(uint32_t)(int32_t)(int16_t)"+q.get};}}'
            d = Op(p[1], z, 0, 'f'); return f'{{{q.pre}r={q.get};{d.pre}{d.put("r")}{logic(z)}}}'
        if o == 'cmpm': x, y = Op(p[0], z, 0, 'e'), Op(p[1], z, 0, 'f'); return f'{{uint32_t s,d;{x.pre}s={x.get};{y.pre}d={y.get};SUB(s,d,{MASK[z]}u,{TOP[z]});}}'
        if o in ('mulu', 'muls', 'divu', 'divs'):
            q, d = Op(p[0], 'w', a+2, 'e'), p[1]
            if o == 'mulu': b = f'r=({d}&0xffff)*s;{d}=r;' + logic('l')
            elif o == 'muls': b = f'r=(uint32_t)((int32_t)(int16_t){d}*(int32_t)(int16_t)s);{d}=r;' + logic('l')
            elif o == 'divu': b = f'if(!s){{pc={a:#x};goto lost;}}r={d}/s;if(r>0xffff)v=1;else{{{d}=({d}%s)<<16|r;n=r>>15&1;z=!r;v=c=0;}}'
            else: b = f'if(!s){{pc={a:#x};goto lost;}}if({d}==0x80000000u&&s==0xffff){{{d}=0;n=z=v=c=0;}}else{{int32_t q=(int32_t){d}/(int16_t)s,w=(int32_t){d}%(int16_t)s;if(q!=(int16_t)q)v=1;else{{r=q&0xffff;{d}=(uint32_t)w<<16|r;n=r>>15&1;z=!r;v=c=0;}}}}'
            return f'{{uint32_t s;{q.pre}s={q.get};{b}}}'
        if o in ('btst', 'bset', 'bclr', 'bchg'):
            w = 'l' if p[1] in REG else 'b'; imm = p[0][0] == '#'; d = Op(p[1], w, a+(4 if imm else 2), 'e'); b = f'{num(p[0]) & (31 if w == "l" else 7)}' if imm else f'({p[0]}&{31 if w == "l" else 7})'
            r = dict(btst='', bset='d|q', bclr='d&~q', bchg='d^q')[o]; return f'{{uint32_t q=1u<<{b},d;{d.pre}d={d.get};z=!(d&q);{d.put(r) if r else ""}}}'
        if o in ('lsl', 'lsr', 'asl', 'asr', 'rol', 'ror', 'roxl', 'roxr'):
            if len(p) == 1: d = Op(p[0], z, a+2, 'e'); cnt = '1'
            else: d = Op(p[1], z, 0, 'e'); cnt = str(num(p[0])) if p[0][0] == '#' else f'({p[0]}&63)'
            return f'{{uint32_t k={cnt};{d.pre}r={d.get};{o.upper()}({MASK[z]}u,{TOP[z]});{d.put("r")}n=r>>{TOP[z]}&1;z=!r;}}'
        if o in ('clr', 'neg', 'not', 'tst'):
            d = Op(p[0], z, a+2, 'e')
            if o == 'clr': return f'{{{d.pre}{d.put("0")}n=v=c=0;z=1;}}'
            if o == 'tst': return f'{{{d.pre}r={d.get};{logic(z)}}}'
            if o == 'not': return f'{{{d.pre}r=~{d.get}&{MASK[z]}u;{d.put("r")}{logic(z)}}}'
            return f'{{uint32_t s;{d.pre}s={d.get};SUB(s,0u,{MASK[z]}u,{TOP[z]});x=c;{d.put("r")}}}'
        b = re.sub(r'(?<=.{2})[iqa]$', '', o) if o != 'eori' else 'eor'
        if o in ('adda', 'suba', 'cmpa') or p[1][0] == 'A' and o in ('addq', 'subq'):
            q = Op(p[0], z, a+2, 'e'); g = q.get if z == 'l' or o in ('addq', 'subq') else f'(uint32_t)(int32_t)(int16_t){q.get}'
            return f'{{uint32_t s;{q.pre}s={g};' + (f'SUB(s,{p[1]},0xffffffffu,31);' if o == 'cmpa' else f'{p[1]}{"+" if b == "add" else "-"}=s;') + '}'
        if b in ('add', 'sub', 'cmp', 'and', 'or', 'eor'):
            q = Op(p[0], z, a+2, 'e'); imm = p[0][0] == '#' and o[-1] != 'q'; d = Op(p[1], z, a+2+(max(2, BYTES[z]) if imm else 0), 'f'); h = f'{{uint32_t s,d;{q.pre}s={q.get};{d.pre}d={d.get};'
            if b in ('add', 'sub', 'cmp'): return h + f'{"ADD" if b == "add" else "SUB"}(s,d,{MASK[z]}u,{TOP[z]});' + ('' if b == 'cmp' else f'x=c;{d.put("r")}') + '}'
            return h + f'r=d{dict([("and", "&"), ("or", "|"), ("eor", "^")])[b]}s;{d.put("r")}{logic(z)}}}'
        raise ValueError(f'{a:x} {t}')
    def text(s, hooks={}):
        out = []; A = sorted(s.ins)
        for i, a in enumerate(A):
            head = f'L{a:x}:' if a in s.lab or 1 else ''
            out.append(f'{head}{hooks.get(a, "")}{s.one(a) or ";"}'); e = a+s.ins[a][0]
            if e != (A[i+1] if i+1 < len(A) else 0) and not re.match(r'(rts|rte|rtr|bra|jmp)\b', s.ins[a][1]): out.append(f'{{pc={e:#x};goto lost;}}')
        return out
def disassemble(rom):
    os.makedirs(BUILD, exist_ok=True); f = os.path.join(BUILD, 'code.json'); subprocess.run(['node', os.path.join(ROOT, 'tests', 'test_code.js'), rom, f], check=True, stdout=subprocess.DEVNULL)
    return {a: (k, re.sub(r'\s+', ' ', t).strip()) for a, k, t in json.load(open(f))}
STOPS = {0x8652: 'start of turn', 0x867A: "the computer is about to play", 0x8680: "the computer has played", 0xB730: 'game over', 0x5EAA: 'menu', 0x8D64: 'time limit reached', 0x86BE: 'the player\'s turn'}
def main(rom, name='engine', hooks=None, opt='-O1', entries=(), halts=()):
    """`hooks`: C slipped in before an instruction; `entries`: extra starting points; `halts`: addresses where it always stops, except when starting again from one of them."""
    ins = {a: v for a, v in disassemble(rom).items() if 0x4FC0 <= a < 0x23000}
    names = [int(g[1], 16) for g in re.finditer(r'^([0-9a-f]+)\|', open(os.path.join(ROOT, 'explorer', 'code.js'), encoding='utf8').read(), re.M)]
    t = Tr(ins, [a for a in [*names, *entries] if a in ins]); hk = {a: f'if(stop>>{i}&1&&steps>1){{pc={a:#x};goto out;}}' for i, a in enumerate(STOPS)}; hk[0x5AC6] = 'pc=rd32(A7);A7+=4;goto dispatch;'; hk.update({a: f'if(steps>1||start!={a:#x}){{pc={a:#x};goto out;}}' for a in halts})
    for a, c in (hooks or {}).items(): hk[a] = hk.get(a, '') + c
    body = t.text(hk); lab = sorted(a for a in t.lab if a in ins)
    src = open(os.path.join(H, 'core.h')).read() + '\nstatic const uint16_t IX[0x12000]={' + ','.join(f'[{a >> 1:#x}]={i+1}' for i, a in enumerate(lab)) + '};\n' + open(os.path.join(H, 'run.h')).read() \
        .replace('/*CASES*/', '\n'.join(f'case {i+1}:goto L{a:x};' for i, a in enumerate(lab))).replace('/*BODY*/', '\n'.join(body))
    c = os.path.join(BUILD, name+'.c'); so = os.path.join(BUILD, name+'.so'); open(c, 'w').write(src)
    subprocess.run(['gcc', opt, '-w', '-fPIC', '-shared', '-fwrapv', '-fno-strict-aliasing', '-o', so, c], check=True)
    print(len(ins), 'instructions translated;', len(lab), 'entry points;', len(t.miss), 'exits outside the scope'); return so
if __name__ == '__main__': main(sys.argv[1])
