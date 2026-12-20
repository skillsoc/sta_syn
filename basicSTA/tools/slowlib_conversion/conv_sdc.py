"""Remap leaf-cell pin and lib-cell references in an SDC to the GPDK045 slow.lib names.
Usage: conv_sdc.py netlist.v[.gz] top in.sdc out.sdc"""
import re, sys, json, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from vparse import parse
cmap = json.load(open(os.path.join(here, 'cellmap.json')))
inv = {}  # new cell -> reverse pin map (old pin names) for every source cell mapping to it
for old, v in cmap.items():
    if v['target']: inv.setdefault(v['target'], {}).update({o: n for o, n in v['pins'].items()})
net, top, src, dst = sys.argv[1:5]
mods = parse(net); flat = {}
def walk(mod, prefix):
    for inst, (cell, _) in mods[mod].items():
        path = prefix + (inst[1:] if inst.startswith('\\') else inst)
        if cell in mods: walk(cell, path + '/')
        else: flat[path] = cell
walk(top, '')
stats = {'pins': 0, 'lib_cells': 0, 'dropped': 0}
def fix_pin(m):
    full = m.group(1); inst, pin = full.rsplit('/', 1)
    cell = flat.get(inst)
    if cell in inv and pin in inv[cell]:
        stats['pins'] += 1; return '{' + inst + '/' + inv[cell][pin] + '}'
    return m.group(0)
out = []
for line in open(src):
    m = re.search(r'get_lib_cells\s+\{?([\w/]+)\}?', line)
    if m and (m.group(1) in cmap or re.fullmatch(r'[A-Z0-9]+_X\d+', m.group(1))):
        t = cmap.get(m.group(1), {'target': None})['target']
        if t is None:
            out.append('# [slow.lib] no equivalent cell: ' + line); stats['dropped'] += 1; continue
        line = line.replace(m.group(1), t); stats['lib_cells'] += 1
    line = re.sub(r'\{([^{}\s]+/[A-Za-z_]\w*)\}', fix_pin, line)
    out.append(line)
open(dst, 'w').write(''.join(out))
print(os.path.basename(dst), stats)
