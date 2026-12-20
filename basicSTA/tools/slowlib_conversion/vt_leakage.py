"""Sum cell leakage (lib cell_leakage_power) of a netlist for one or more liberty files.
Usage: vt_leakage.py netlist.v[.gz] lib1.lib [lib2.lib ...]"""
import re, sys, gzip
from collections import Counter
net = sys.argv[1]
leak = {}
for f in sys.argv[2:]:
    unit = re.search(r'leakage_power_unit\s*:\s*"?([\d.]+)(\w+)', open(f).read())
    for m in re.finditer(r'^\s*cell\s*\(\s*"?(\w+)"?\s*\)\s*\{.*?cell_leakage_power\s*:\s*([-\d.eE+]+)', open(f).read(), re.S | re.M):
        leak[m.group(1)] = float(m.group(2))
txt = (gzip.open(net, 'rt') if net.endswith('.gz') else open(net)).read()
cnt = Counter(re.findall(r'^\s*([A-Z][A-Z0-9_]+)\s+[\\\w]', txt, re.M))
tot = sum(leak[c] * n for c, n in cnt.items() if c in leak)
used = sum(n for c, n in cnt.items() if c in leak)
print(f'{net}: {used} lib cells, total cell leakage = {tot:.2f} {unit.group(2) if unit else ""} (x{unit.group(1) if unit else 1})')
