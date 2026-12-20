"""Remap cell and pin names in a SPEF to match conv_netlist.py output.
Pass 1 learns instance -> cell from '*I inst:pin dir ... *D CELL'; pass 2 rewrites every
'inst:PIN' reference (CONN/CAP/RES) and the *D cell name. Net internal nodes (net:123) untouched."""
import re, sys, json, gzip, os
here = os.path.dirname(os.path.abspath(__file__))
cmap = json.load(open(os.path.join(here, 'cellmap.json')))
src, dst = sys.argv[1], sys.argv[2]
op = lambda f, m: gzip.open(f, m + 't') if f.endswith('.gz') else open(f, m)
inst_cell = {}
for line in op(src, 'r'):
    if line.startswith('*I ') and '*D ' in line:
        ref = line.split()[1]; inst = ref.rsplit(':', 1)[0]
        inst_cell[inst] = line.split('*D ')[1].split()[0]
node = re.compile(r'(?<![\w*])(\*?[^\s:]+):([A-Za-z_]\w*)(?=\s|$)')
def fix(m):
    inst, pin = m.group(1), m.group(2)
    c = inst_cell.get(inst)
    if c in cmap and cmap[c]['target']:
        pin = cmap[c]['pins'].get(pin, pin)
    return f'{inst}:{pin}'
n = 0
with op(dst, 'w') as fo:
    in_nets = False
    for line in op(src, 'r'):
        if line.startswith('*D_NET') or line.startswith('*R_NET'): in_nets = True
        if in_nets and ':' in line:
            if line.startswith('*I ') and '*D ' in line:
                head, cell = line.split('*D ')
                c = cell.split()[0]
                if c in cmap and cmap[c]['target']: cell = cell.replace(c, cmap[c]['target'], 1)
                line = node.sub(fix, head) + '*D ' + cell
            elif not line.startswith('*D_NET'):
                line = node.sub(fix, line)
            n += 1
        fo.write(line)
print(os.path.basename(src), 'instances', len(inst_cell), 'lines touched', n)
