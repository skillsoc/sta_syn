import json, re, itertools, sys, gzip
from boolexpr import parse, truth
slow = json.load(open('slow.json')); nan = json.load(open('nangate.json'))
# cells not in the FreePDK45 lib but used by the OpenROAD-style netlists
nan['CLKBUF_X1'] = nan['CLKBUF_X2'] = nan['CLKBUF_X3'] = {'pins': {'A': {'dir': 'input', 'func': None}, 'Z': {'dir': 'output', 'func': 'A'}}, 'seq': None}
used = set(json.load(open('used_cells.json')))
PHYS = re.compile(r'^(FILLCELL|TAPCELL|ANTENNA)_')
def drive(name):
    m = re.search(r'X(\d+|L)$', name)
    if not m: return 1.0
    return 0.5 if m.group(1) == 'L' else float(m.group(1))
def base_family(name): return re.sub(r'X(\d+|L)$', '', name)
SEQ = {'DFF': 'DFFX', 'DFFR': 'DFFRX', 'DFFS': 'DFFSX', 'DFFRS': 'DFFSRX', 'SDFF': 'SDFFX', 'SDFFR': 'SDFFRX',
       'SDFFS': 'SDFFSX', 'SDFFRS': 'SDFFSRX', 'DLL': 'TLATNX', 'DLH': 'TLATX'}
def sig(cell):
    ins = sorted(p for p, v in cell['pins'].items() if v['dir'] == 'input')
    outs = sorted(p for p, v in cell['pins'].items() if v['dir'] == 'output')
    return ins, outs
# pre-compute slow combinational truth tables
slow_comb = {}
for n, c in slow.items():
    if c['seq']: continue
    ins, outs = sig(c)
    if any(c['pins'][o]['func'] is None for o in outs) or not outs: continue
    slow_comb[n] = (ins, outs, {o: parse(c['pins'][o]['func']) for o in outs})
def pick(cands, want):
    return min(cands, key=lambda n: (abs(__import__('math').log(drive(n) / want)), -drive(n)))
cmap = {}
for nc in sorted(used):
    if PHYS.match(nc): cmap[nc] = {'target': None, 'pins': {}}; continue
    fam = re.sub(r'_X\d+$', '', nc); want = drive(nc.replace('_X', 'X'))
    c = nan[nc]
    if fam in SEQ:
        cands = [n for n in slow if re.fullmatch(SEQ[fam] + r'(\d+|L)', n)]
        t = pick(cands, want)
        pm = {p: p for p in c['pins']}
        assert set(pm) <= set(slow[t]['pins']), (nc, t)
        cmap[nc] = {'target': t, 'pins': pm}; continue
    ins, outs = sig(c)
    nexpr = {o: parse(c['pins'][o]['func']) for o in outs}
    matches = {}
    for sn, (sins, souts, sexpr) in slow_comb.items():
        if len(sins) != len(ins) or len(souts) != len(outs): continue
        isclk = sn.startswith('CLK'); want_clk = nc.startswith('CLKBUF')
        if isclk != want_clk or sn.startswith(('DLY', 'HOLD', 'TBUF')): continue
        found = None
        for perm in itertools.permutations(sins):
            pm = dict(zip(ins, perm))                       # nangate input -> slow input
            order = [pm[i] for i in ins]
            ntt = {o: truth(nexpr[o], ins) for o in outs}
            stt = {so: truth(sexpr[so], order) for so in souts}
            for operm in itertools.permutations(souts):
                if all(ntt[o] == stt[so] for o, so in zip(outs, operm)):
                    found = dict(pm); found.update(dict(zip(outs, operm))); break
            if found: break
        if found: matches[sn] = found
    if not matches: print('NO MATCH', nc); continue
    # stay in one family (e.g. NAND2X*) - choose family of the best drive match
    t = pick(list(matches), want)
    cmap[nc] = {'target': t, 'pins': matches[t]}
json.dump(cmap, open('cellmap.json', 'w'), indent=1)
for k, v in cmap.items(): print(f"{k:12s} -> {str(v['target']):10s} {' '.join(f'{a}:{b}' for a,b in v['pins'].items() if a!=b)}")
