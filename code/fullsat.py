# Search for sequences over C_6^4 = C_2^4 x C_3^4 of the form
#   prod_{alpha in F_2^4} (alpha, b(alpha))^5  *  (light terms, mult <= 2)
# with no 6-term zero-sum, where b: F_2^4 -> F_3^4 is unknown (its image is a
# 16-cap) and the light terms are unknown.  Lazy clause generation.
#
# Valid structural clauses used (all follow from the 16 heavy points of
# multiplicity 5, see NOTES):
#  * image of b is a cap (pattern h^2 h'^2 h''^2),
#  * a light (lam,q) has q not in the cap and q off every secant of the cap,
#  * at most 2 light terms share the same q (pattern y y' y'' h^3).
import sys, itertools, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from zs import zerosums_fast
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

P3 = [tuple(v) for v in itertools.product(range(3), repeat=4)]
PI = {p: i for i, p in enumerate(P3)}
LAB = [tuple(v) for v in itertools.product(range(2), repeat=4)]
LI = {l: i for i, l in enumerate(LAB)}

def third(u, v): return tuple((-a - b) % 3 for a, b in zip(u, v))
LINES = set()
for u in P3:
    for v in P3:
        if u < v:
            w = third(u, v)
            LINES.add(tuple(sorted((PI[u], PI[v], PI[w]))))
LINES = sorted(LINES)

def to_g(lam, q):
    return tuple((3 * a + 4 * b) % 6 for a, b in zip(lam, q))

class Full:
    def __init__(self, K, frame=True, lab_break=True, extra=None):
        self.n = 0
        cl = []
        def nv():
            self.n += 1; return self.n
        self.nv = nv
        self.u = [nv() for _ in P3]
        self.E = [[nv() for _ in LAB] for _ in P3]
        self.Lb = [[nv() for _ in range(4)] for _ in P3]
        for p in range(81):
            cl.append([-self.u[p]] + self.E[p])
            for a in range(16):
                cl.append([-self.E[p][a], self.u[p]])
                for j in range(4):
                    cl.append([-self.E[p][a], self.Lb[p][j] if LAB[a][j] else -self.Lb[p][j]])
                for b in range(a + 1, 16):
                    cl.append([-self.E[p][a], -self.E[p][b]])
        for a in range(16):
            col = [self.E[p][a] for p in range(81)]
            enc = CardEnc.equals(lits=col, bound=1, top_id=self.n, encoding=EncType.seqcounter)
            self.n = max(self.n, enc.nv); cl += enc.clauses
        for (a, b, c) in LINES:
            cl.append([-self.u[a], -self.u[b], -self.u[c]])
        # lights
        self.V = {}
        self.w = [nv() for _ in P3]   # some light uses q
        for q in range(81):
            terms = []
            for l in range(16):
                v1, v2 = nv(), nv()
                cl.append([-v2, v1]); cl.append([-v1, self.w[q]])
                cl.append([-v1, -self.u[q]])
                self.V[(l, q)] = (v1, v2); terms += [v1, v2]
            cl.append([-self.w[q]] + [self.V[(l, q)][0] for l in range(16)])
            enc = CardEnc.atmost(lits=terms, bound=2, top_id=self.n, encoding=EncType.seqcounter)
            self.n = max(self.n, enc.nv); cl += enc.clauses
        for (a, b, c) in LINES:
            for (x, y, z) in ((a, b, c), (b, c, a), (c, a, b)):
                cl.append([-self.w[z], -self.u[x], -self.u[y]])
        allv = [v for k in self.V for v in self.V[k]]
        enc = CardEnc.atleast(lits=allv, bound=K, top_id=self.n, encoding=EncType.totalizer)
        self.n = max(self.n, enc.nv); cl += enc.clauses
        if frame:
            for p in [(0,0,0,0), (1,0,0,0), (0,1,0,0), (0,0,1,0), (0,0,0,1)]:
                cl.append([self.u[PI[p]]])
            if lab_break:
                cl.append([self.E[PI[(0,0,0,0)]][LI[(0,0,0,0)]]])
                cl.append([self.E[PI[(1,0,0,0)]][LI[(1,0,0,0)]]])
                cl.append([self.E[PI[(0,1,0,0)]][LI[(0,1,0,0)]]])
                cl.append([self.E[PI[(0,0,1,0)]][LI[(1,1,0,0)]], self.E[PI[(0,0,1,0)]][LI[(0,0,1,0)]]])
        if extra: cl += extra(self)
        self.xm = {}
        self.s = Cadical153(bootstrap_with=cl)

    def xorv(self, O, j):
        k = (O, j)
        if k in self.xm: return self.xm[k]
        if len(O) == 1: v = self.Lb[O[0]][j]
        else:
            a = self.xorv(O[:-1], j); b = self.Lb[O[-1]][j]; v = self.nv()
            for c in ([-v, a, b], [-v, -a, -b], [v, -a, b], [v, a, -b]): self.s.add_clause(c)
        self.xm[k] = v
        return v

    def forbid(self, hm, ym):
        """hm: dict point-index->mult (heavy, by b-point), ym: dict (l,q)->mult."""
        cl = [-self.u[p] for p in hm]
        lam = [0] * 4
        for (l, q), m in ym.items():
            cl.append(-self.V[(l, q)][m - 1])
            if m % 2:
                for j in range(4): lam[j] ^= LAB[l][j]
        O = tuple(sorted(p for p, m in hm.items() if m % 2))
        if not O:
            if any(lam): return False
            self.s.add_clause(cl); return True
        for j in range(4):
            x = self.xorv(O, j); cl.append(-x if lam[j] else x)
        self.s.add_clause(cl); return True

    def decode(self, model):
        ms = set(l for l in model if l > 0)
        heavy = {}
        for p in range(81):
            if self.u[p] in ms:
                for a in range(16):
                    if self.E[p][a] in ms: heavy[p] = a
        lights = {}
        for k, (v1, v2) in self.V.items():
            m = (v1 in ms) + (v2 in ms)
            if m: lights[k] = m
        return heavy, lights

def seq_of(heavy, lights):
    seq = {}; org = {}
    for p, a in heavy.items():
        g = to_g(LAB[a], P3[p]); seq[g] = 5; org[g] = ('h', p)
    for (l, q), m in lights.items():
        g = to_g(LAB[l], P3[q]); seq[g] = m; org[g] = ('l', (l, q))
    return seq, org

def run(K, maxit=10**6, log=None, **kw):
    F = Full(K, **kw)
    it = 0; t0 = time.time(); nc = 0
    while it < maxit:
        it += 1
        if not F.s.solve(): return None, it, nc
        heavy, lights = F.decode(F.s.get_model())
        seq, org = seq_of(heavy, lights)
        zs = zerosums_fast(seq)
        if not zs: return (heavy, lights, seq), it, nc
        for z in zs:
            hm = {}; ym = {}
            for g, m in z.items():
                o = org[g]
                if o[0] == 'h': hm[o[1]] = m
                else: ym[o[1]] = m
            if F.forbid(hm, ym): nc += 1
        if log and it % 100 == 0:
            print(f'K={K} it={it} clauses={nc} t={time.time()-t0:.0f}s', file=log, flush=True)
    return 'timeout', it, nc

if __name__ == '__main__':
    K = int(sys.argv[1])
    r, it, nc = run(K, log=sys.stderr)
    if r is None: print('UNSAT', K, it, nc)
    elif r == 'timeout': print('TIMEOUT', K, it, nc)
    else:
        heavy, lights, seq = r
        print('SAT', K, it, nc, sum(seq.values()))
        for g, m in sorted(seq.items()): print(''.join(map(str, g)), m)
