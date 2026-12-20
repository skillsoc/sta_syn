"""Very small graph-based STA used only to pick sensible clock periods.
NLDM lookup, lumped load (pin caps + SPEF total net cap), ideal clocks, no wire RC delay,
no CRPR/SI.  Usage: minista.py lib.json netlist.v spef.gz sdc [uncert_setup uncert_hold]"""
import sys, json, gzip, re, bisect
from collections import defaultdict
from vparse import parse
lib = json.load(open(sys.argv[1])); netf, spef, sdc = sys.argv[2:5]
us = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0; uh = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
def interp(ax, x):
    if ax is None or len(ax) == 1: return 0, 0, 0.0
    j = min(max(bisect.bisect_left(ax, x) - 1, 0), len(ax) - 2)
    return j, j + 1, (x - ax[j]) / (ax[j + 1] - ax[j])
def look(t, x1, x2):
    v = t['v']
    if t['i2'] is None:
        row = v[0] if isinstance(v[0], list) else v
        a, b, f = interp(t['i1'], x1); return row[a] + (row[b] - row[a]) * f
    a, b, f = interp(t['i1'], x1); c, d, g = interp(t['i2'], x2)
    lo = v[a][c] + (v[a][d] - v[a][c]) * g; hi = v[b][c] + (v[b][d] - v[b][c]) * g
    return lo + (hi - lo) * f
mods = parse(netf); top = [m for m in mods if not any(c == m for mm in mods.values() for c, _ in mm.values())][0]
insts = mods[top]
# ports
txt = (gzip.open(netf, 'rt') if netf.endswith('gz') else open(netf)).read()
ports = {}
for kind, rng, names in re.findall(r'^\s*(input|output)\s*(\[\d+:\d+\])?\s*([^;]+);', txt, re.M):
    for n in names.split(','):
        n = n.strip()
        if rng:
            hi, lo = map(int, rng[1:-1].split(':'))
            for b in range(min(hi, lo), max(hi, lo) + 1): ports[f'{n}[{b}]'] = kind
        else: ports[n] = kind
norm = lambda n: n.replace('\\', '').replace(' ', '')
wcap = defaultdict(float); nmap = {}
if spef != '-':
    for line in gzip.open(spef, 'rt'):
        if line.startswith('*') and line[1:2].isdigit() and ':' not in line and len(line.split()) == 2:
            k, v = line.split(); nmap[k] = norm(v)
        elif line.startswith('*D_NET'):
            _, n, c = line.split()[:3]; wcap[nmap.get(n, norm(n))] = float(c)
# connectivity
drivers = {}; loads = defaultdict(list); cap = defaultdict(float)
for i, (c, conns) in insts.items():
    for p, n in conns.items():
        n = norm(n)
        if not n or c not in lib or p not in lib[c]: continue
        if lib[c][p]['dir'] == 'output': drivers[n] = (i, p)
        else: loads[n].append((i, p)); cap[n] += lib[c][p]['cap']
for n in list(cap) + list(drivers): cap[n] += wcap.get(n, 0.0)
# SDC: clock period, io delays
period = float(re.search(r'-period\s+([\d.]+)', open(sdc).read()).group(1))
clkports = set(re.findall(r'create_clock.*get_ports\s+\{?(\w+)', open(sdc).read()))
idel = {}; odel = {}
for kind, val, port in re.findall(r'set_(input|output)_delay\s+([\d.]+).*?get_ports\s+\{?([^}\]]+)\}?\]', open(sdc).read()):
    (idel if kind == 'input' else odel)[port.strip()] = float(val)
# clock network: everything reachable from clock ports through buffers/inverters
clknets = set(clkports)
for ip in re.findall(r'create_clock.*get_pins\s+\{([^}]+)\}', open(sdc).read()):
    inst, pin = ip.rsplit('/', 1)
    for n, (i, p) in drivers.items():
        if norm(i) == inst and p == pin: clknets.add(n)
work = list(clknets)
while work:
    n = work.pop()
    for i, p in loads[n]:
        c, conns = insts[i]
        if not any(lib[c][q]['clock'] for q in lib[c] if q == p) and lib[c][p]['dir'] == 'input' and \
           all(a['type'] == 'combinational' for q in lib[c] for a in lib[c][q]['arcs'] if lib[c][q]['dir'] == 'output') and \
           len([q for q in lib[c] if lib[c][q]['dir'] == 'input']) == 1:
            for q, nn in conns.items():
                if lib[c][q]['dir'] == 'output' and norm(nn) not in clknets: clknets.add(norm(nn)); work.append(norm(nn))
# arrival propagation (max & min), per net, rise/fall
INF = 1e9
amax = {}; amin = {}; smax = {}; smin = {}
CLKS = 0.05
def setv(n, at_max, at_min, sl_max, sl_min):
    amax[n] = at_max; amin[n] = at_min; smax[n] = sl_max; smin[n] = sl_min
for p, k in ports.items():
    if k == 'input' and p not in clkports and p not in clknets:
        d = idel.get(p, 0.0); setv(p, [d, d], [d, d], [CLKS] * 2, [CLKS] * 2)
# build instance dependency graph
inst_out = defaultdict(list)
for n, (i, p) in drivers.items(): inst_out[i].append((p, n))
def arcs_to(c, op): return lib[c][op]['arcs']
SEQ_START = {'rising_edge', 'falling_edge'}
THRU = {'combinational', 'clear', 'preset'}
order = []; state = {}
sys.setrecursionlimit(100000)
def visit(i):
    st = state.get(i)
    if st == 2: return
    if st == 1: return  # loop: break it
    state[i] = 1
    c, conns = insts[i]
    for p, n in conns.items():
        n = norm(n)
        if c in lib and p in lib[c] and lib[c][p]['dir'] != 'output' and n in drivers and n not in clknets:
            if any(a['rel'] == p and a['type'] in THRU for q in lib[c] if lib[c][q]['dir'] == 'output' for a in lib[c][q]['arcs']):
                visit(drivers[n][0])
    state[i] = 2; order.append(i)
for i in insts:
    if insts[i][0] in lib: visit(i)
for i in order:
    c, conns = insts[i]; pin_net = {p: norm(n) for p, n in conns.items()}
    for op, on in inst_out[i]:
        if on in clknets: continue
        L = cap[on]; rmax = [-INF, -INF]; rmin = [INF, INF]; tmax = [0, 0]; tmin = [INF, INF]
        for a in arcs_to(c, op):
            ip = a['rel']; inn = pin_net.get(ip)
            if a['type'] in SEQ_START:
                ins = ([0.0, 0.0], [0.0, 0.0], [CLKS] * 2, [CLKS] * 2)
            elif a['type'] in THRU and inn in amax:
                ins = (amax[inn], amin[inn], smax[inn], smin[inn])
            else: continue
            for o, (tk, sk) in enumerate((('cell_rise', 'rise_transition'), ('cell_fall', 'fall_transition'))):
                if tk not in a: continue
                if a['type'] in SEQ_START: srcs = [0]
                elif a['sense'] == 'positive_unate': srcs = [o]
                elif a['sense'] == 'negative_unate': srcs = [1 - o]
                else: srcs = [0, 1]
                for s in srcs:
                    dmx = look(a[tk], ins[2][s], L); dmn = look(a[tk], ins[3][s], L)
                    rmax[o] = max(rmax[o], ins[0][s] + dmx); rmin[o] = min(rmin[o], ins[1][s] + dmn)
                    if sk in a: tmax[o] = max(tmax[o], look(a[sk], ins[2][s], L)); tmin[o] = min(tmin[o], look(a[sk], ins[3][s], L))
        if rmax[0] > -INF or rmax[1] > -INF:
            rmax = [x if x > -INF else max(rmax) for x in rmax]; rmin = [x if x < INF else min(rmin) for x in rmin]
            tmin = [x if x < INF else 0.05 for x in tmin]
            setv(on, rmax, rmin, tmax, tmin)
# endpoints
setup_sl = []; hold_sl = []
for i, (c, conns) in insts.items():
    if c not in lib: continue
    for p, n in conns.items():
        n = norm(n)
        if p not in lib[c] or n not in amax: continue
        for a in lib[c][p]['arcs']:
            if a['type'] not in ('setup_rising', 'hold_rising', 'setup_falling', 'hold_falling'): continue
            for o, tk in enumerate(('rise_constraint', 'fall_constraint')):
                if tk not in a: continue
                if a['type'].startswith('setup'):
                    req = period - look(a[tk], smax[n][o], CLKS) - us
                    setup_sl.append((req - amax[n][o], f'{i}/{p}'))
                else:
                    hold_sl.append((amin[n][o] - look(a[tk], smin[n][o], CLKS) - uh, f'{i}/{p}'))
for p, d in odel.items():
    if p in amax: setup_sl.append((period - d - max(amax[p]), p))
def summ(sl, name):
    ep = {}
    for s, e in sl: ep[e] = min(ep.get(e, INF), s)
    v = sorted(ep.values())
    neg = [x for x in v if x < 0]
    print(f'  {name}: endpoints={len(v)} WNS={v[0]:.3f} TNS={sum(neg):.2f} violating={len(neg)}  worst5={[round(x,3) for x in v[:5]]}')
    return v[0]
print(f'{netf} period={period} insts={len(insts)} clocknets={len(clknets)} timed_nets={len(amax)}')
w = summ(setup_sl, 'setup'); summ(hold_sl, 'hold')
print(f'  critical path ~ {period - w:.3f} ns')
