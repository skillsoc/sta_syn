# Extract cell/pin/function info from a liberty file into JSON
import sys, json, re
from liberty.parser import parse_liberty
lib = parse_liberty(open(sys.argv[1]).read())
out = {}
for c in lib.get_groups('cell'):
    name = str(c.args[0]).strip('"')
    d = {'pins': {}, 'seq': None}
    for p in c.get_groups('pin'):
        pn = str(p.args[0]).strip('"')
        dirn = str(p['direction']) if p['direction'] else ''
        fn = p['function']
        d['pins'][pn] = {'dir': dirn, 'func': str(fn).strip('"') if fn is not None else None,
                         'clock': str(p['clock']) == 'true' if p['clock'] else False}
    for kind in ('ff', 'latch', 'statetable'):
        g = c.get_groups(kind)
        if g:
            gg = g[0]
            d['seq'] = {'kind': kind, 'args': [str(a) for a in gg.args],
                        'attrs': {str(a.name): str(a.value).strip('"') for a in gg.attributes}}
    test = c.get_groups('test_cell')
    d['test_cell'] = bool(test)
    out[name] = d
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(len(out), 'cells')
