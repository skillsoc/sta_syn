# Dump timing arcs, pin caps and table axes of a liberty file to JSON for the mini STA.
import sys, json, re
from liberty.parser import parse_liberty
src, dst = sys.argv[1], sys.argv[2]
txt = open(src).read(); lib = parse_liberty(txt)
tmpl = {}
for kind in ('lu_table_template', 'power_lut_template'):
    for g in lib.get_groups(kind):
        ax = []
        for k in ('index_1', 'index_2'):
            v = g[k]
            ax.append([float(x) for x in str(v[0]).strip('"').split(',')] if v else None)
        tmpl[str(g.args[0])] = ax
def table(g):
    a1 = [float(x) for x in str(g['index_1'][0]).strip('"').split(',')] if g['index_1'] else tmpl.get(str(g.args[0]), [None, None])[0]
    a2 = [float(x) for x in str(g['index_2'][0]).strip('"').split(',')] if g['index_2'] else tmpl.get(str(g.args[0]), [None, None])[1]
    v = g.get_array('values').tolist()
    return {'i1': a1, 'i2': a2, 'v': v}
out = {}
for c in lib.get_groups('cell'):
    cn = str(c.args[0]).strip('"'); pins = {}
    for p in c.get_groups('pin'):
        pn = str(p.args[0]).strip('"')
        d = {'dir': str(p['direction']), 'cap': float(p['capacitance'] or 0), 'clock': str(p['clock']) == 'true', 'arcs': []}
        for t in p.get_groups('timing'):
            a = {'rel': str(t['related_pin']).strip('"'), 'type': str(t['timing_type'] or 'combinational'),
                 'sense': str(t['timing_sense'] or 'non_unate')}
            for k in ('cell_rise', 'cell_fall', 'rise_transition', 'fall_transition', 'rise_constraint', 'fall_constraint'):
                g = t.get_groups(k)
                if g: a[k] = table(g[0])
            d['arcs'].append(a)
        pins[pn] = d
    out[cn] = pins
json.dump(out, open(dst, 'w'))
print(dst, len(out))
