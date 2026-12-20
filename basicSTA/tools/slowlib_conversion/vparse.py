# Small structural-Verilog parser: modules -> {inst: (cell, {pin: net})}
import re, gzip
def rd(f): return (gzip.open(f, 'rt') if f.endswith('.gz') else open(f)).read()
TOK = re.compile(r'\\\S+|[A-Za-z_][\w$]*|\d+\'[bBhHdD][0-9a-fA-F_xXzZ]+|\d+|[()\[\]{},;.:=]|\S')
KW = {'input', 'output', 'inout', 'wire', 'assign', 'reg', 'supply0', 'supply1', 'tri'}
def parse(path):
    t = rd(path)
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S); t = re.sub(r'//[^\n]*', ' ', t)
    toks = TOK.findall(t); i = 0; mods = {}; n = len(toks)
    while i < n:
        if toks[i] == 'module':
            name = toks[i + 1]; insts = {}; i += 2
            while toks[i] != ';': i += 1
            i += 1
            while toks[i] != 'endmodule':
                if toks[i] in KW:
                    while toks[i] != ';': i += 1
                    i += 1; continue
                cell = toks[i]; inst = toks[i + 1].rstrip(); i += 2
                assert toks[i] == '(', (path, cell, inst, toks[i:i + 5])
                depth = 0; conns = {}; j = i
                while True:
                    tk = toks[j]
                    if tk == '(': depth += 1
                    elif tk == ')':
                        depth -= 1
                        if depth == 0: break
                    elif tk == '.' and depth == 1:
                        pin = toks[j + 1]; assert toks[j + 2] == '('
                        k = j + 3; d2 = 1; net = []
                        while True:
                            if toks[k] == '(': d2 += 1
                            elif toks[k] == ')':
                                d2 -= 1
                                if d2 == 0: break
                            net.append(toks[k]); k += 1
                        conns[pin] = ' '.join(net); j = k
                    j += 1
                i = j + 1
                assert toks[i] == ';', (path, inst, toks[i:i + 3]); i += 1
                insts[inst] = (cell, conns)
            mods[name] = insts; i += 1
        else: i += 1
    return mods
