"""Convert a Nangate/FreePDK45 gate-level netlist to the GPDK045 slow.lib cell set.
Instance and net names are kept; cell names and pin names are remapped; physical-only
cells (FILLCELL/TAPCELL/ANTENNA) are removed.  Usage: conv_netlist.py in.v[.gz] out.v[.gz]"""
import re, sys, json, gzip, os
here = os.path.dirname(os.path.abspath(__file__))
cmap = json.load(open(os.path.join(here, 'cellmap.json')))
def rd(f): return (gzip.open(f, 'rt') if f.endswith('.gz') else open(f)).read()
def wr(f, t): (gzip.open(f, 'wt') if f.endswith('.gz') else open(f, 'w')).write(t)
src, dst = sys.argv[1], sys.argv[2]
txt = rd(src)
names = '|'.join(sorted(map(re.escape, cmap), key=len, reverse=True))
inst_re = re.compile(r'^([ \t]*)(' + names + r')(\s+)(\\\S+\s|[A-Za-z_][\w$]*)(\s*)\((.*?)\)\s*;[ \t]*\n?', re.M | re.S)
stats = {'converted': 0, 'removed': 0}
def sub(m):
    ind, cell, sp1, inst, sp2, body = m.groups()
    tgt = cmap[cell]
    if tgt['target'] is None:
        stats['removed'] += 1; return ''
    pm = tgt['pins']
    def pin(pm_):
        p = pm_.group(1)
        if p not in pm: raise SystemExit(f'pin {p} of {cell} {inst} not mapped')
        return '.' + pm[p] + pm_.group(2)
    body2 = re.sub(r'\.([A-Za-z_]\w*)(\s*\()', pin, body)
    stats['converted'] += 1
    return f'{ind}{tgt["target"]}{sp1}{inst}{sp2}({body2});\n'
out = inst_re.sub(sub, txt)
hdr = ('// Converted from Nangate/FreePDK45 cells to GPDK045 slow.lib cells by conv_netlist.py\n'
       '// Instance and net names are unchanged; physical-only cells (fill/tap) removed.\n')
wr(dst, hdr + out)
print(os.path.basename(src), stats)
