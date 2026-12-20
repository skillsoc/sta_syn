"""Flatten a hierarchical structural netlist into one module (bit-blasted, union-find aliases).
Output net names use the top-most alias (Encounter SPEF convention). Usage: flatten.py in.v.gz top out.v"""
import re, sys, gzip
from vparse import parse, rd
src, top, dst = sys.argv[1:4]
txt = re.sub(r'/\*.*?\*/', ' ', rd(src), flags=re.S); txt = re.sub(r'//[^\n]*', ' ', txt)
mods = parse(src)
decl = {}; assigns = {}
for m in re.finditer(r'\bmodule\s+(\S+)\s*\((.*?)\);(.*?)\bendmodule', txt, re.S):
    name, body = m.group(1), m.group(3); d = {}
    for kind, rng, names in re.findall(r'^\s*(input|output|inout|wire)\s*(\[\s*\d+\s*:\s*\d+\s*\])?\s*([^;]+);', body, re.M):
        for n in names.split(','):
            n = n.strip()
            if not n: continue
            if rng:
                hi, lo = map(int, re.findall(r'\d+', rng)); bits = list(range(hi, lo - 1, -1)) if hi >= lo else list(range(hi, lo + 1))
            else: bits = None
            if kind != 'wire' or n not in d: d[n] = (kind, bits)
    decl[name] = d
    assigns[name] = re.findall(r'\bassign\s+(.+?)\s*=\s*(.+?)\s*;', body)
ITEM = re.compile(r"\s*(\\[^\s,{}]+|[A-Za-z_][\w$]*)\s*(\[\s*(\d+)\s*(?::\s*(\d+))?\s*\])?\s*|\s*(\d+)'[bB]([01xXzZ_]+)\s*")
def bits_of(expr, mod):
    e = expr.strip()
    if e.startswith('{'): e = e[1:e.rindex('}')]
    out = []
    for part in [p for p in re.split(r',(?![^\[]*\])', e) if p.strip()]:
        m = ITEM.fullmatch(part)
        if not m: raise SystemExit(f'cannot parse {part!r} in {mod}')
        if m.group(5):
            v = m.group(6).replace('_', ''); w = int(m.group(5)); v = v.rjust(w, '0')[-w:]
            out += [f'1\'b{c}' for c in v]; continue
        n = m.group(1).strip()
        if n.startswith('\\') and '[' in n and m.group(2) is None:
            out.append(n[1:]); continue
        n = n.lstrip('\\')
        if m.group(2):
            hi = int(m.group(3)); lo = int(m.group(4)) if m.group(4) else hi
            rng = range(hi, lo - 1, -1) if hi >= lo else range(hi, lo + 1)
            out += [f'{n}[{b}]' for b in rng]
        else:
            k = decl[mod].get(n)
            if k and k[1] is not None: out += [f'{n}[{b}]' for b in k[1]]
            else: out.append(n)
    return out
def detok(s):  # vparse joins tokens with spaces; restore brackets
    return re.sub(r'\s*\[\s*(\d+)\s*(:)?\s*(\d+)?\s*\]', lambda m: '[' + m.group(1) + (':' + m.group(3) if m.group(2) else '') + ']', s)
par = {}
def find(x):
    while par.get(x, x) != x:
        par[x] = par.get(par[x], par[x]); x = par[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb: return
    # prefer constants, then shallower hierarchy names as representative
    key = lambda n: (0 if n.startswith("1'b") else 1, n.count('/'), len(n))
    if key(rb) < key(ra): ra, rb = rb, ra
    par[rb] = ra
leaf = []
def elab(mod, path, portmap):
    def res(b):
        if b.startswith("1'b"): return b
        if b in portmap: return portmap[b]
        return (path + '/' + b) if path else b
    for lhs, rhs in assigns[mod]:
        L = bits_of(lhs, mod); R = bits_of(rhs, mod)
        for a, b in zip(L[::-1], R[::-1]): union(res(a), res(b))
    for inst, (cell, conns) in mods[mod].items():
        iname = inst.lstrip('\\'); ipath = (path + '/' + iname) if path else iname
        if cell in mods:
            pm = {}
            for p, e in conns.items():
                if not e.strip(): continue
                pb = decl[cell][p][1]
                cb = [f'{p}[{b}]' for b in pb] if pb is not None else [p]
                eb = [res(x) for x in bits_of(detok(e), mod)]
                for a, b in zip(cb[::-1], eb[::-1]): pm[a] = b
            # unconnected child ports become local nets
            elab(cell, ipath, pm)
        else:
            leaf.append((cell, ipath, {p: res(bits_of(detok(e), mod)[0]) for p, e in conns.items() if e.strip()}))
elab(top, '', {})
esc = lambda n: n if re.fullmatch(r'[A-Za-z_][\w$]*', n) or n.startswith("1'b") else '\\' + n + ' '
ports = decl[top]
with open(dst, 'w') as f:
    plist = list(ports)
    f.write(f'module {top}_flat ({", ".join(plist)});\n')
    for n, (k, b) in ports.items():
        if k in ('input', 'output'): f.write(f' {k} {"[%d:%d] " % (b[0], b[-1]) if b else ""}{n};\n')
    for cell, ip, conns in leaf:
        f.write(f' {cell} {esc(ip)} (' + ', '.join(f'.{p}({esc(find(n))})' for p, n in conns.items()) + ');\n')
    f.write('endmodule\n')
print('leaf instances', len(leaf), 'aliases', len(par))
