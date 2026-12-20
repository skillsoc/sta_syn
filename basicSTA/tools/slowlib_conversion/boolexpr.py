# Minimal Liberty boolean expression evaluator (supports ! ' ^ & * space + |)
import re
TOK = re.compile(r"\s*([A-Za-z_][A-Za-z0-9_\[\]]*|[01]|[()!'^&*+|])")
def tokenize(s):
    s = s.strip().strip('"'); out = []; i = 0
    while i < len(s):
        if s[i].isspace(): i += 1; continue
        m = TOK.match(s, i)
        if not m: raise ValueError('bad expr ' + s)
        out.append(m.group(1)); i = m.end()
    return out
class P:
    def __init__(s, toks): s.t = toks; s.i = 0
    def peek(s): return s.t[s.i] if s.i < len(s.t) else None
    def eat(s): v = s.t[s.i]; s.i += 1; return v
    def parse(s):
        e = s.orx()
        if s.peek() is not None: raise ValueError('trailing ' + str(s.t[s.i:]))
        return e
    def orx(s):
        e = s.andx()
        while s.peek() in ('+', '|'): s.eat(); r = s.andx(); e = ('or', e, r)
        return e
    def andx(s):
        e = s.xorx()
        while True:
            p = s.peek()
            if p in ('&', '*'): s.eat(); e = ('and', e, s.xorx())
            elif p is not None and (p == '(' or p == '!' or re.match(r'[A-Za-z_01]', p)): e = ('and', e, s.xorx())
            else: return e
    def xorx(s):
        e = s.unary()
        while s.peek() == '^': s.eat(); e = ('xor', e, s.unary())
        return e
    def unary(s):
        if s.peek() == '!': s.eat(); return ('not', s.unary())
        e = s.atom()
        while s.peek() == "'": s.eat(); e = ('not', e)
        return e
    def atom(s):
        p = s.eat()
        if p == '(':
            e = s.orx(); assert s.eat() == ')'; return e
        if p in ('0', '1'): return ('const', int(p))
        return ('var', p)
def parse(s): return P(tokenize(s)).parse()
def ev(e, env):
    k = e[0]
    if k == 'var': return env[e[1]]
    if k == 'const': return e[1]
    if k == 'not': return 1 - ev(e[1], env)
    a, b = ev(e[1], env), ev(e[2], env)
    return a & b if k == 'and' else a | b if k == 'or' else a ^ b
def truth(e, ins):
    n = len(ins); res = 0
    for v in range(1 << n):
        env = {ins[j]: (v >> j) & 1 for j in range(n)}
        res |= ev(e, env) << v
    return res
