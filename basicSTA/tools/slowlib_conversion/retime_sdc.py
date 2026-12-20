"""Scale clock period (and I/O delays proportionally) of an OpenROAD write_sdc file."""
import re, sys
src, dst, newp = sys.argv[1], sys.argv[2], float(sys.argv[3])
t = open(src).read(); oldp = float(re.search(r'-period\s+([\d.]+)', t).group(1)); k = newp / oldp
t = re.sub(r'(-period\s+)([\d.]+)', lambda m: f'{m.group(1)}{newp:.4f}', t)
t = re.sub(r'(set_(?:input|output)_delay\s+)([\d.]+)', lambda m: f'{m.group(1)}{float(m.group(2)) * k:.4f}', t)
hdr = f'# Re-timed for GPDK045 slow.lib (1.08V/125C): period {oldp} -> {newp} ns, I/O delays scaled x{k:.3f}\n'
open(dst, 'w').write(hdr + t); print(dst, oldp, '->', newp)
