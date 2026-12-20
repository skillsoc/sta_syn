"""Rename every slow.lib cell in a converted netlist to its _HVT or _LVT variant.
Usage: vt_netlist.py slow.lib in.v[.gz] out.v[.gz] HVT|LVT"""
import re, sys, gzip
lib, src, dst, vt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].upper()
cells = set(re.findall(r'^\s*cell\s*\(\s*"?(\w+)"?\s*\)', open(lib).read(), re.M))
op = lambda f, m: gzip.open(f, m + 't') if f.endswith('.gz') else open(f, m)
pat = re.compile(r'^(\s*)(' + '|'.join(sorted(cells, key=len, reverse=True)) + r')(\s+)', re.M)
t = op(src, 'r').read(); n = [0]
def f(m): n[0] += 1; return f'{m.group(1)}{m.group(2)}_{vt}{m.group(3)}'
op(dst, 'w').write(pat.sub(f, t)); print(dst, n[0], 'cells renamed')
